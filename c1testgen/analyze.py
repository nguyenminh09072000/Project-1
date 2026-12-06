"""Error taxonomy and test-quality metrics for the generated suites.

    python -m c1testgen.analyze [config.yaml]

Writes into ``results_dir``:
  errors_raw.csv  one row per raw suite and failure category (before any cleaning)
  repair.csv      one row per pytest run inside the LLM feedback loops
  quality.csv     static readability / oracle metrics per suite
"""
from __future__ import annotations

import ast
import csv
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

from .config import load_config
from .errors import classify
from .execution import run_pytest

RAW_TOOLS = ["pynguin", "llm_zero"]
QUALITY_TOOLS = ["pynguin", "llm_zero", "llm_mut"]


def _suite_dirs(cfg, tools):
    targets = {t.module: t for t in cfg.targets()}
    for rep_dir in sorted((cfg.results_dir / "tests").glob("rep*")):
        for tool in tools:
            for d in sorted((rep_dir / tool).glob("*")):
                if d.name in targets and (d / "meta.json").exists():
                    yield int(rep_dir.name[3:]), tool, targets[d.name], d


def raw_errors(cfg, rep, tool, target, suite: Path) -> list[dict]:
    """Run every raw test file twice and classify what fails."""
    work = cfg.work_dir / "analyze" / f"rep{rep}" / tool / target.module
    shutil.rmtree(work, ignore_errors=True)
    (work / "tests").mkdir(parents=True)
    counts: Counter = Counter()
    total = passed = 0
    for src in sorted(suite.glob("test_*.py")):
        f = work / "tests" / src.name
        shutil.copy2(src, f)
        runs = [run_pytest(f.parent, target.src_root, work / f"{src.stem}_{i}.xml",
                           files=[f]) for i in range(2)]
        a, b = runs
        if a.collection_error and not any(o.status == "passed" for o in a.outcomes):
            counts[classify(a.output)] += 1
            total += 1
            continue
        total += a.total
        passed += a.passed
        fail_a = {o.nodeid: o for o in a.failed}
        fail_b = {o.nodeid for o in b.failed}
        for node, o in fail_a.items():
            counts[classify(o.message) if node in fail_b else "flaky"] += 1
        counts["flaky"] += len(fail_b - set(fail_a))
    base = {"rep": rep, "tool": tool, "module": target.module, "tests": total, "passed": passed}
    return [{**base, "category": c, "count": n} for c, n in counts.items() if n] or \
           [{**base, "category": "none", "count": 0}]


def repair_rows(cfg) -> list[dict]:
    rows = []
    for log in sorted((cfg.results_dir / "tests").glob("rep*/logs/*/runs.jsonl")):
        rep, module = int(log.parts[-4][3:]), log.parent.name
        for line in log.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            stage, _, step = r["tag"].rpartition("_")
            cats = Counter(x["category"] for x in r["failures"])
            rows.append({"rep": rep, "module": module, "stage": stage, "step": step,
                         "passed": r["passed"], "failed": r["failed"],
                         "collection_error": int(r["collection_error"]),
                         "categories": json.dumps(cats)})
    return rows


def quality(suite: Path) -> dict:
    """Static metrics that approximate how readable / meaningful the tests are."""
    tests = xfail = numbered = no_oracle = asserts = lines = 0
    names = generic = 0
    longest = 0
    for f in sorted(suite.glob("test_*.py")):
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
                longest = max(longest, len(node.value))
            if not (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and node.name.startswith("test")):
                continue
            tests += 1
            lines += node.end_lineno - node.lineno + 1
            numbered += bool(re.fullmatch(r"test(_case)?_?\d+", node.name))
            xfail += any("xfail" in ast.dump(d) for d in node.decorator_list)
            checks = 0
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assert):
                    checks += 1
                elif isinstance(sub, ast.Attribute) and sub.attr in ("raises", "warns"):
                    checks += 1
                elif isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    names += 1
                    generic += bool(re.fullmatch(r"var_\d+|[a-z]\d*", sub.id))
            asserts += checks
            no_oracle += checks == 0
    def share(x, n):
        return round(x / n, 4) if n else 0.0
    return {"tests": tests, "xfail_share": share(xfail, tests), "numbered_name_share": share(numbered, tests),
            "generic_var_share": share(generic, names), "asserts_per_test": share(asserts, tests),
            "no_oracle_share": share(no_oracle, tests), "lines_per_test": share(lines, tests),
            "longest_literal": longest}


def _write(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"[analyze] {path.name}: {len(rows)} rows")


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    cfg = load_config(argv[0] if argv else None)
    errors = []
    for item in _suite_dirs(cfg, RAW_TOOLS):
        errors += raw_errors(cfg, *item)
    _write(cfg.results_dir / "errors_raw.csv", errors)
    _write(cfg.results_dir / "repair.csv", repair_rows(cfg))
    _write(cfg.results_dir / "quality.csv",
           [{"rep": rep, "tool": tool, "module": t.module, **quality(d)}
            for rep, tool, t, d in _suite_dirs(cfg, QUALITY_TOOLS)])


if __name__ == "__main__":
    main()
