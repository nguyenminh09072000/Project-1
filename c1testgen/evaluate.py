"""Uniform evaluation of every generated suite.

For each ``results/tests/rep<r>/<tool>/<module>/`` directory:
  1. copy the suite to a scratch dir and *clean* it (drop non-importable files,
     remove failing / flaky tests) – identical for all tools;
  2. measure line + branch coverage of the module under test (coverage.py);
  3. measure the mutation score (mutmut);
  4. append one row to ``results/metrics.csv``.
"""
from __future__ import annotations

import csv
import json
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .config import Config, ModuleTarget
from .coverage_eval import empty_coverage, measure
from .execution import clean_suite
from .mutation import run_mutation

FIELDS = ["rep", "tool", "project", "module", "tests_raw", "passed_raw", "pass_rate_raw",
          "tests_final", "removed_tests", "dropped_files", "statements", "covered_lines",
          "branches", "covered_branches", "line_coverage", "branch_coverage", "mutants",
          "killed", "survived", "timeouts", "mutation_score", "mutation_error",
          "generation_seconds", "llm_calls", "input_tokens", "output_tokens",
          "cache_read_tokens", "cost_usd"]

_lock = threading.Lock()


def _suites(cfg: Config, tools: list[str] | None, modules: list[str] | None):
    root = cfg.results_dir / "tests"
    targets = {t.module: t for t in cfg.targets()}
    for rep_dir in sorted(root.glob("rep*")):
        for tool_dir in sorted(p for p in rep_dir.iterdir() if p.is_dir() and p.name != "logs"):
            if tools and tool_dir.name not in tools:
                continue
            for mod_dir in sorted(p for p in tool_dir.iterdir() if p.is_dir()):
                if mod_dir.name not in targets or (modules and mod_dir.name not in modules):
                    continue
                yield int(rep_dir.name[3:]), tool_dir.name, targets[mod_dir.name], mod_dir


def evaluate_suite(cfg: Config, rep: int, tool: str, target: ModuleTarget, suite_dir: Path,
                   mutation: bool) -> dict:
    ev = cfg.evaluation
    tt, st = int(ev.get("test_timeout", 10)), int(ev.get("suite_timeout", 600))
    base = cfg.work_dir / "eval" / f"rep{rep}" / tool / target.module_id
    if base.exists():
        shutil.rmtree(base, ignore_errors=True)
    tests = base / "tests"
    tests.mkdir(parents=True)
    for f in suite_dir.glob("test_*.py"):
        shutil.copy2(f, tests / f.name)
    meta = {}
    if (suite_dir / "meta.json").exists():
        meta = json.loads((suite_dir / "meta.json").read_text(encoding="utf-8"))

    clean = clean_suite(tests, target.src_root, base / "scratch", tt, st)
    if any(tests.glob("test_*.py")):
        cov = measure(target, tests, base / "cov", tt, st)
    else:
        cov = empty_coverage(target)
    row = {"rep": rep, "tool": tool, "project": target.project.name, "module": target.module,
           "tests_raw": clean.tests_raw, "passed_raw": clean.passed_raw,
           "pass_rate_raw": round(clean.passed_raw / clean.tests_raw, 4) if clean.tests_raw else 0.0,
           "tests_final": clean.tests_final, "removed_tests": clean.removed_tests,
           "dropped_files": len(clean.dropped_files), **cov.as_dict()}
    if mutation and any(tests.glob("test_*.py")):
        mres = run_mutation(target, tests, base / "mut", ev.get("mutation_engine", "fast"))
        row.update(mres.as_dict())
    else:
        row.update({"mutants": "", "killed": 0, "survived": "", "timeouts": 0,
                    "mutation_score": 0.0 if mutation else "", "mutation_error": "empty suite" if mutation else ""})
    for k in ("generation_seconds", "llm_calls", "input_tokens", "output_tokens",
              "cache_read_tokens", "cost_usd"):
        row[k] = meta.get(k, "")
    # keep the cleaned suite next to the generated one for inspection
    cleaned = suite_dir / "_cleaned"
    if cleaned.exists():
        shutil.rmtree(cleaned)
    shutil.copytree(tests, cleaned, ignore=shutil.ignore_patterns("__pycache__", "*.xml"))
    return row


def _write_row(path: Path, row: dict) -> None:
    with _lock:
        rows = []
        if path.exists():
            with path.open(newline="", encoding="utf-8") as f:
                rows = [r for r in csv.DictReader(f)
                        if not (r["rep"] == str(row["rep"]) and r["tool"] == row["tool"]
                                and r["module"] == row["module"])]
        rows.append({k: row.get(k, "") for k in FIELDS})
        rows.sort(key=lambda r: (int(r["rep"]), r["module"], r["tool"]))
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)


def evaluate_all(cfg: Config, tools=None, modules=None, mutation: bool | None = None,
                 jobs: int | None = None) -> Path:
    mutation = cfg.evaluation.get("mutation", True) if mutation is None else mutation
    jobs = jobs or int(cfg.evaluation.get("jobs", 1))
    out = cfg.results_dir / "metrics.csv"
    todo = list(_suites(cfg, tools, modules))
    print(f"[evaluate] {len(todo)} suite(s), mutation={mutation}, jobs={jobs}")
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futs = {pool.submit(evaluate_suite, cfg, rep, tool, t, d, mutation): (rep, tool, t.module)
                for rep, tool, t, d in todo}
        for fut in as_completed(futs):
            rep, tool, mod = futs[fut]
            try:
                row = fut.result()
            except Exception as e:  # keep going; report the failure
                print(f"[evaluate] rep{rep} {tool:10s} {mod}: ERROR {e!r}")
                continue
            _write_row(out, row)
            print(f"[evaluate] rep{rep} {tool:10s} {mod:28s} tests={row['tests_final']:>4} "
                  f"line={row['line_coverage']:.1%} branch={row['branch_coverage']:.1%} "
                  f"mut={row['mutation_score'] if row['mutation_score'] == '' else format(row['mutation_score'], '.1%')}")
    return out
