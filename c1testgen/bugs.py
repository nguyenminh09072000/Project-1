"""Seeded-bug experiment: do generated tests expose a bug, or lock it in?

    python -m c1testgen.bugs --tools llm pynguin [--config config_v2.yaml]

For each module, K single-line bugs (taken from mutmut's operators, one per
documented function, each confirmed to change behaviour by a reference suite) are
injected together into a *copy* of the sources. Each tool generates tests from the
buggy copy (no repair loop). Every bug i is then judged by comparing the raw suite
on the buggy code and on the code where only bug i is fixed:

  detected   some test fails with the bug and passes once it is fixed
  enshrined  some test passes with the bug and fails once it is fixed

LLM conditions: ``llm_code`` (the normal prompt: implementation assumed correct)
and ``llm_spec`` (told the code may be buggy; derive expectations from docs).
"""
from __future__ import annotations

import argparse
import ast
import csv
import dataclasses
import json
import random
import shutil
from pathlib import Path

from . import prompts, pynguin_runner
from .config import ROOT, Config, ModuleTarget, load_config
from .execution import run_pytest
from .llm import Conversation, LLMRefusal, extract_code
from .llm_cli import CliClient
from .mutation import generate_mutants

MODULES = ["string_utils.validation", "toolz.itertoolz", "toolz.dicttoolz", "boltons.mathutils",
           "string_utils.manipulation"]
BUGS_PER_MODULE = 5
LLM_REPS = 3
SEED = 2026

SPEC_SYSTEM = prompts.SYSTEM.replace(
    "The tests are regression tests: the current implementation is assumed to be correct, so every "
    "assertion must state what the code *actually* returns or raises today.",
    "The implementation MAY CONTAIN BUGS. Every assertion must state what the code SHOULD return or "
    "raise according to its documented intent (docstrings, names, comments), even if the current "
    "code behaves differently.")
assert SPEC_SYSTEM != prompts.SYSTEM


def _buggy_dir(cfg: Config, module: str) -> Path:
    return cfg.results_dir / "bugs" / "sources" / module


def _write_variant(cfg: Config, target: ModuleTarget, lines: list[str], dest: Path) -> Path:
    shutil.rmtree(dest, ignore_errors=True)
    for pkg in target.project.packages:
        shutil.copytree(target.src_root / pkg, dest / pkg, ignore=shutil.ignore_patterns("__pycache__"))
    (dest / target.rel_path).write_text("".join(lines), encoding="utf-8")
    return dest


def _functions(source: str) -> list[tuple[str, int, int]]:
    """(name, first body line, last line) of public documented functions, docstring excluded."""
    out = []
    for node in ast.walk(ast.parse(source)):
        if (isinstance(node, ast.FunctionDef) and not node.name.startswith("_")
                and ast.get_docstring(node) and len(node.body) > 1):
            out.append((node.name, node.body[1].lineno, node.end_lineno))
    return out


def select_bugs(cfg: Config, target: ModuleTarget) -> list[dict]:
    path = _buggy_dir(cfg, target.module) / "bugs.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    source = target.file.read_text(encoding="utf-8")
    original = source.splitlines(keepends=True)
    reference = sorted((ROOT / "results/tests/rep0/pynguin" / target.module / "_cleaned").glob("test_*.py"))
    functions = _functions(source)
    mutants = generate_mutants(source, target.rel_path.as_posix())
    random.Random(SEED).shuffle(mutants)
    work = cfg.work_dir / "bugs" / "select" / target.module
    chosen, used = [], set()
    for m in mutants:
        if len(chosen) == BUGS_PER_MODULE:
            break
        new = m["source"].splitlines(keepends=True)
        if len(new) != len(original):
            continue
        diff = [i for i, (a, b) in enumerate(zip(original, new)) if a != b]
        if len(diff) != 1 or "XX" in new[diff[0]]:
            continue
        before, after = original[diff[0]].strip(), new[diff[0]].strip()
        # keep plausible logic bugs: drop "x = None" and broken %-formatting (they just crash)
        if after.endswith("= None") and not before.endswith("= None") or after.count("%") < before.count("%"):
            continue
        line = diff[0] + 1
        func = next((f for f in functions if f[1] <= line <= f[2]), None)
        if not func or func[0] in used:
            continue
        variant = _write_variant(cfg, target, new, work / "src")
        res = run_pytest(reference[0].parent, variant, work / "ref.xml", suite_timeout=120, files=reference)
        if not res.failed or res.collection_error and not res.outcomes:
            continue  # possibly equivalent, or breaks the import
        used.add(func[0])
        chosen.append({"line": line, "function": func[0], "original": original[diff[0]].rstrip(),
                       "buggy": new[diff[0]].rstrip(), "new_line": new[diff[0]]})
        print(f"[bugs] {target.module} L{line} {func[0]}: {new[diff[0]].strip()}")
    _write_variant(cfg, target, _apply(original, chosen), _buggy_dir(cfg, target.module) / "src")
    path.write_text(json.dumps(chosen, indent=2), encoding="utf-8")
    return chosen


def _apply(original: list[str], bugs: list[dict], skip: int | None = None) -> list[str]:
    lines = list(original)
    for i, b in enumerate(bugs):
        if i != skip:
            lines[b["line"] - 1] = b["new_line"]
    return lines


def generate_llm(cfg: Config, target: ModuleTarget, condition: str, rep: int) -> None:
    out = cfg.results_dir / "bugs" / "tests" / f"rep{rep}" / condition / target.module
    test_file = out / f"test_{target.module.replace('.', '_')}_bug.py"
    if test_file.exists():
        return
    out.mkdir(parents=True, exist_ok=True)
    client = CliClient(cfg.llm, cfg.pricing, out / "calls.jsonl")
    source = (_buggy_dir(cfg, target.module) / "src" / target.rel_path).read_text(encoding="utf-8")
    system = SPEC_SYSTEM if condition == "llm_spec" else prompts.SYSTEM
    try:
        text = client.send(Conversation(system),
                           prompts.initial(target.module, target.rel_path.as_posix(), source), condition)
    except LLMRefusal as e:
        print(f"[bugs] {condition} {target.module}: {e}")
        return
    test_file.write_text(extract_code(text), encoding="utf-8")
    print(f"[bugs] {condition} rep{rep} {target.module}: done")


def generate_pynguin(cfg: Config, target: ModuleTarget) -> None:
    out_cfg = dataclasses.replace(cfg, results_dir=cfg.results_dir / "bugs",
                                  work_dir=cfg.work_dir / "bugs_pynguin")
    if (out_cfg.results_dir / "tests/rep0/pynguin" / target.module / "meta.json").exists():
        return
    buggy = ModuleTarget(target.project, target.module, _buggy_dir(cfg, target.module) / "src")
    pynguin_runner.generate(out_cfg, buggy, 0)


def judge(cfg: Config, only_tools: list[str] | None = None, suffix: str = "") -> None:
    targets = {t.module: t for t in cfg.targets()}
    rows, alarms, tests_detail = [], [], []
    for suite in sorted((cfg.results_dir / "bugs" / "tests").glob("rep*/*/*")):
        files = sorted(suite.glob("test_*.py"))
        if not files:
            continue
        rep, tool, module = int(suite.parts[-3][3:]), suite.parts[-2], suite.name
        if only_tools and tool not in only_tools:
            continue
        target = targets[module]
        bugs = select_bugs(cfg, target)
        original = target.file.read_text(encoding="utf-8").splitlines(keepends=True)
        work = cfg.work_dir / "bugs" / "judge" / f"rep{rep}" / tool / module
        shutil.rmtree(work, ignore_errors=True)
        (work / "tests").mkdir(parents=True)
        copies = [Path(shutil.copy2(f, work / "tests" / f.name)) for f in files]

        def run(skip):
            src = _write_variant(cfg, target, _apply(original, bugs, skip), work / f"src_{skip}")
            res = run_pytest(work / "tests", src, work / f"r_{skip}.xml", suite_timeout=300, files=copies)
            return {o.nodeid: o.status for o in res.outcomes}

        buggy = run(None)
        clean_src = _write_variant(cfg, target, original, work / "src_clean")
        clean = run_pytest(work / "tests", clean_src, work / "r_clean.xml", suite_timeout=300, files=copies)
        alarms.append({"rep": rep, "tool": tool, "module": module,
                       "tests": len(clean.outcomes), "fail_on_correct_code": len(clean.failed)})
        clean_fail = sorted(o.nodeid for o in clean.failed)
        for i, b in enumerate(bugs):
            fixed = run(i)
            both = buggy.keys() & fixed.keys()
            detected = sum(buggy[n] != "passed" and fixed[n] == "passed" for n in both)
            enshrined = sum(buggy[n] == "passed" and fixed[n] != "passed" for n in both)
            tests_detail.append({"rep": rep, "tool": tool, "module": module, "bug": i, "function": b["function"],
                                 "detecting": sorted(n for n in both if buggy[n] != "passed" and fixed[n] == "passed"),
                                 "enshrining": sorted(n for n in both if buggy[n] == "passed" and fixed[n] != "passed"),
                                 "all": sorted(both), "fail_on_correct_code": clean_fail})
            rows.append({"rep": rep, "tool": tool, "module": module, "bug": i, "function": b["function"],
                         "tests": len(buggy), "detecting_tests": detected, "enshrining_tests": enshrined,
                         "outcome": "detected" if detected else "enshrined" if enshrined else "missed"})
        print(f"[bugs] judged rep{rep} {tool} {module}")
    with (cfg.results_dir / f"bugs_false_alarms{suffix}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(alarms[0]))
        w.writeheader()
        w.writerows(alarms)
    (cfg.results_dir / f"bugs_tests{suffix}.json").write_text(json.dumps(tests_detail), encoding="utf-8")
    out = cfg.results_dir / f"bugs{suffix}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"[bugs] {out.name}: {len(rows)} rows")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config_v2.yaml")
    ap.add_argument("--tools", nargs="*", default=["llm", "pynguin"], choices=["llm", "pynguin"])
    ap.add_argument("--judge", action="store_true")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    for target in cfg.targets(MODULES):
        select_bugs(cfg, target)
        if "llm" in a.tools:
            for rep in range(LLM_REPS):
                for condition in ("llm_code", "llm_spec"):
                    generate_llm(cfg, target, condition, rep)
        if "pynguin" in a.tools:
            generate_pynguin(cfg, target)
    if a.judge:
        judge(cfg)


if __name__ == "__main__":
    main()
