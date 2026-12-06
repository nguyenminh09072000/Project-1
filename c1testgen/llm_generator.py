"""LLM-based unit test generator (the tool under study).

Pipeline per module, one append-only conversation with Claude:

  1. initial      – prompt with the numbered module source  -> snapshot ``llm_zero``
  2. repair       – run the file, feed failures back (<= N iterations), then drop
                    tests that still fail                      -> snapshot ``llm_repair``
  3. coverage     – feed uncovered lines/branches back, ask for extra tests,
                    repair them                                -> snapshot ``llm_cov``
  4. mutation     – feed surviving mutmut mutants back, ask for tests that
                    kill them, repair them                     -> snapshot ``llm_mut``

Each snapshot is a separate "tool variant" in the evaluation, which gives an
ablation study (what each feedback loop adds) from a single run.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from . import prompts
from .config import Config, ModuleTarget
from .coverage_eval import annotate_missing, measure
from .errors import classify, scrub
from .execution import PytestResult, remove_tests, run_pytest
from .llm import ClaudeClient, Conversation, LLMRefusal, extract_code
from .llm_cli import CliClient
from .mutation import run_mutation

VARIANTS = ["llm_zero", "llm_repair", "llm_cov", "llm_mut"]


def _slug(module: str) -> str:
    return module.replace(".", "_")


def _format_failures(res: PytestResult, limit: int) -> str:
    if res.collection_error and not res.outcomes:
        return res.output[-limit:]
    parts = []
    per = max(800, limit // max(1, len(res.failed)))
    for o in res.failed:
        msg = o.message.strip()
        if len(msg) > per:
            msg = msg[:per // 2] + "\n...\n" + msg[-per // 2:]
        parts.append(f"### {o.nodeid}\n{msg}")
    text = "\n\n".join(parts)
    return text[:limit]


class LLMTestGenerator:
    def __init__(self, cfg: Config, target: ModuleTarget, out_root: Path, work: Path):
        self.cfg = cfg
        self.t = target
        self.out_root = out_root
        self.work = work
        self.suite = work / "suite"
        self.scratch = work / "scratch"
        log = out_root / "logs" / f"{target.module_id}.jsonl"
        if log.exists():
            log.unlink()
        client_cls = CliClient if cfg.llm.get("backend") == "cli" else ClaudeClient
        self.client = client_cls(cfg.llm, cfg.pricing, log)
        self.trace = out_root / "logs" / target.module_id   # prompts, versions, failures
        if self.trace.exists():
            shutil.rmtree(self.trace)
        (self.trace / "versions").mkdir(parents=True)
        self.conv = Conversation(prompts.SYSTEM)
        self.ev = cfg.evaluation
        self.t0 = time.time()
        self.history: list[dict] = []

    # ------------------------------------------------------------------ utils
    def _record(self, name: str, row: dict) -> None:
        with (self.trace / name).open("a", encoding="utf-8") as out:
            out.write(scrub(json.dumps(row, ensure_ascii=False)) + "\n")

    def _run(self, f: Path, tag: str) -> PytestResult:
        res = run_pytest(self.suite, self.t.src_root, self.scratch / f"{tag}.xml",
                         self.ev.get("test_timeout", 10), self.ev.get("suite_timeout", 600), files=[f])
        broken = res.collection_error and not res.outcomes
        failures = [{"test": o.name, "category": classify(o.message), "message": o.message.strip()[:1500]}
                    for o in res.failed]
        if broken:
            failures = [{"test": "<file>", "category": classify(res.output), "message": res.output[-1500:]}]
        self._record("runs.jsonl", {"tag": tag, "file": f.name, "passed": res.passed,
                                    "failed": len(res.failed), "collection_error": broken,
                                    "failures": failures})
        return res

    def _snapshot(self, variant: str) -> None:
        dest = self.out_root / variant / self.t.module_id
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        for f in sorted(self.suite.glob("test_*.py")):
            shutil.copy2(f, dest / f.name)
        u = self.client.usage
        meta = {"tool": variant, "module": self.t.module, "project": self.t.project.name,
                "model": self.client.model, "effort": self.client.effort,
                "generation_seconds": round(time.time() - self.t0, 1),
                "llm_seconds": round(u.seconds, 1), "llm_calls": u.calls,
                "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                "cache_read_tokens": u.cache_read_tokens, "cache_write_tokens": u.cache_write_tokens,
                "cost_usd": round(u.cost(self.client.price), 4), "history": self.history}
        (dest / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        print(f"  [{self.t.module}] snapshot {variant}: "
              f"{len(list(dest.glob('test_*.py')))} file(s), ${meta['cost_usd']}")

    def _ask_for_file(self, prompt: str, f: Path, purpose: str) -> bool:
        try:
            text = self.client.send(self.conv, prompt, purpose)
        except LLMRefusal as e:
            print(f"  [{self.t.module}] {purpose}: {e}")
            self._record("turns.jsonl", {"purpose": purpose, "prompt": prompt, "refusal": str(e)})
            return False
        self._record("turns.jsonl", {"purpose": purpose, "file": f.name, "prompt": prompt, "response": text})
        code = extract_code(text)
        f.write_text(code, encoding="utf-8")
        (self.trace / "versions" / f"{purpose}__{f.name}").write_text(code, encoding="utf-8")
        return True

    def _repair_and_clean(self, f: Path, stage: str) -> None:
        max_iter = int(self.cfg.llm.get("max_repair_iters", 3))
        limit = int(self.cfg.llm.get("max_feedback_chars", 12000))
        res = self._run(f, f"{stage}_r0")
        for i in range(max_iter):
            if not res.failed and not (res.collection_error and not res.outcomes):
                break
            self.history.append({"stage": stage, "repair_iter": i, "passed": res.passed,
                                 "failed": len(res.failed),
                                 "collection_error": res.collection_error and not res.outcomes})
            prompt = prompts.repair(res.passed, len(res.failed), _format_failures(res, limit),
                                    res.collection_error and not res.outcomes)
            if not self._ask_for_file(prompt, f, f"{stage}_repair{i}"):
                break
            res = self._run(f, f"{stage}_r{i + 1}")
        # drop whatever still fails (twice, to also catch flaky tests)
        for j in range(3):
            if res.collection_error and not res.outcomes:
                print(f"  [{self.t.module}] {f.name}: still not importable -> dropped")
                f.unlink()
                return
            if not res.failed:
                break
            remove_tests(f, {(tuple(o.classes), o.name) for o in res.failed})
            res = self._run(f, f"{stage}_clean{j}")
        self.history.append({"stage": stage, "final_passed": res.passed, "final_failed": len(res.failed)})
        if res.failed or res.passed == 0:
            f.unlink(missing_ok=True)

    def _coverage(self, tag: str):
        return measure(self.t, self.suite, self.scratch / f"cov_{tag}",
                       self.ev.get("test_timeout", 10), self.ev.get("suite_timeout", 600))

    # --------------------------------------------------------------- pipeline
    def run(self) -> None:
        if self.work.exists():
            shutil.rmtree(self.work, ignore_errors=True)
        self.suite.mkdir(parents=True)
        self.scratch.mkdir(parents=True)
        slug = _slug(self.t.module)
        source = self.t.file.read_text(encoding="utf-8")

        # 1. initial generation
        f0 = self.suite / f"test_{slug}_llm.py"
        ok = self._ask_for_file(prompts.initial(self.t.module, self.t.rel_path.as_posix(), source),
                                f0, "initial")
        if not ok:
            for v in VARIANTS:
                self._snapshot(v)
            return
        self._snapshot("llm_zero")

        # 2. repair loop
        self._repair_and_clean(f0, "initial")
        self._snapshot("llm_repair")

        # 3. coverage-guided rounds
        prev = None
        for k in range(int(self.cfg.llm.get("coverage_rounds", 2))):
            cov = self._coverage(f"r{k}")
            self.history.append({"stage": f"coverage{k}", "line": cov.line_cov, "branch": cov.branch_cov})
            if cov.line_cov >= 1.0 and cov.branch_cov >= 1.0:
                break
            if prev is not None and (cov.covered_lines, cov.covered_branches) <= prev:
                break  # last round brought nothing
            prev = (cov.covered_lines, cov.covered_branches)
            annotated = annotate_missing(self.t, cov)
            fk = self.suite / f"test_{slug}_llm_cov{k + 1}.py"
            if not self._ask_for_file(prompts.coverage_round(cov.line_cov, cov.branch_cov, annotated, fk.name),
                                      fk, f"coverage{k + 1}"):
                break
            self._repair_and_clean(fk, f"coverage{k + 1}")
        self._snapshot("llm_cov")

        # 4. mutation-guided rounds
        for k in range(int(self.cfg.llm.get("mutation_rounds", 1))):
            mres = run_mutation(self.t, self.suite, self.work / "mut",
                                self.ev.get("mutation_engine", "fast"))
            self.history.append({"stage": f"mutation{k}", **mres.as_dict()})
            if mres.error or not mres.survivors:
                break
            n = int(self.cfg.llm.get("max_mutants_in_prompt", 20))
            diffs = mres.survivor_diffs[:n]
            fk = self.suite / f"test_{slug}_llm_mut{k + 1}.py"
            if not self._ask_for_file(prompts.mutation_round(mres.score, "\n\n".join(diffs), fk.name),
                                      fk, f"mutation{k + 1}"):
                break
            self._repair_and_clean(fk, f"mutation{k + 1}")
        self._snapshot("llm_mut")


def generate(cfg: Config, target: ModuleTarget, rep: int) -> None:
    out_root = cfg.results_dir / "tests" / f"rep{rep}"
    work = cfg.work_dir / f"gen_llm_rep{rep}" / target.module_id
    if (out_root / "llm_mut" / target.module_id / "meta.json").exists():
        print(f"  [{target.module}] llm rep{rep}: already done, skipped")
        return
    LLMTestGenerator(cfg, target, out_root, work).run()
