"""Line + branch coverage of the module under test (coverage.py)."""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .config import ModuleTarget
from .execution import make_env, run, run_pytest


@dataclass
class CoverageResult:
    statements: int = 0
    covered_lines: int = 0
    branches: int = 0
    covered_branches: int = 0
    missing_lines: list[int] = field(default_factory=list)
    missing_branches: list[tuple[int, int]] = field(default_factory=list)
    tests_passed: int = 0
    tests_failed: int = 0

    @property
    def line_cov(self) -> float:
        return self.covered_lines / self.statements if self.statements else 0.0

    @property
    def branch_cov(self) -> float:
        return self.covered_branches / self.branches if self.branches else 1.0

    def as_dict(self) -> dict:
        return {"statements": self.statements, "covered_lines": self.covered_lines,
                "branches": self.branches, "covered_branches": self.covered_branches,
                "line_coverage": round(self.line_cov, 4), "branch_coverage": round(self.branch_cov, 4)}


def empty_coverage(target: ModuleTarget) -> CoverageResult:
    """Coverage of an empty suite (every test was removed): 0 covered, static totals."""
    return _static_totals(target, CoverageResult())


def measure(target: ModuleTarget, test_dir: Path, scratch: Path, test_timeout: int = 10,
            suite_timeout: int = 600) -> CoverageResult:
    scratch.mkdir(parents=True, exist_ok=True)
    data = scratch / ".coverage"
    if data.exists():
        data.unlink()
    module_file = str(target.file.resolve())
    prefix = [sys.executable, "-m", "coverage", "run", "--branch", f"--data-file={data}",
              f"--include={module_file}"]
    pr = run_pytest(test_dir, target.src_root, scratch / "cov_junit.xml", test_timeout,
                    suite_timeout, prefix=prefix)
    out_json = scratch / "coverage.json"
    if out_json.exists():
        out_json.unlink()
    run([sys.executable, "-m", "coverage", "json", f"--data-file={data}", "-o", str(out_json),
         f"--include={module_file}"], test_dir, make_env(target.src_root), 120)
    res = CoverageResult(tests_passed=pr.passed, tests_failed=len(pr.failed))
    if not out_json.exists():
        return _static_totals(target, res)
    info = json.loads(out_json.read_text(encoding="utf-8"))
    files = info.get("files", {})
    entry = None
    for name, val in files.items():
        if Path(name).resolve() == target.file.resolve() or name.replace("\\", "/").endswith(
                target.rel_path.as_posix()):
            entry = val
            break
    if entry is None:
        return _static_totals(target, res)
    s = entry["summary"]
    res.statements = s["num_statements"]
    res.covered_lines = s["covered_lines"]
    res.branches = s.get("num_branches", 0)
    res.covered_branches = s.get("covered_branches", 0)
    res.missing_lines = entry.get("missing_lines", [])
    res.missing_branches = [tuple(b) for b in entry.get("missing_branches", [])]
    return res


def _static_totals(target: ModuleTarget, res: CoverageResult) -> CoverageResult:
    """When nothing ran (no data), compute statement/branch totals via coverage's parser."""
    from coverage.parser import PythonParser

    parser = PythonParser(filename=str(target.file))
    parser.parse_source()
    res.statements = len(parser.statements)
    exits: dict[int, int] = {}
    for a, _b in parser.arcs():
        if a > 0:
            exits[a] = exits.get(a, 0) + 1
    res.branches = sum(n for n in exits.values() if n > 1)
    res.covered_lines = res.covered_branches = 0
    res.missing_lines = sorted(parser.statements)
    return res


def annotate_missing(target: ModuleTarget, cov: CoverageResult, context: int = 2,
                     max_chars: int = 15000) -> str:
    """Source excerpts with uncovered lines marked '>>' (CoverUp-style prompt)."""
    lines = target.file.read_text(encoding="utf-8").splitlines()
    missing = set(cov.missing_lines)
    branch_src: dict[int, list[int]] = {}
    for a, b in cov.missing_branches:
        branch_src.setdefault(a, []).append(b)
    interesting = sorted(missing | set(branch_src))
    if not interesting:
        return ""
    show: set[int] = set()
    for ln in interesting:
        show.update(range(max(1, ln - context), min(len(lines), ln + context) + 1))
    out, prev = [], 0
    for ln in sorted(show):
        if ln != prev + 1:
            out.append("   ...")
        mark = ">>" if ln in missing else "  "
        note = ""
        if ln in branch_src:
            dests = ", ".join("exit" if d < 0 else str(d) for d in branch_src[ln])
            note = f"    # BRANCH NOT TAKEN: {ln} -> {dests}"
        out.append(f"{mark}{ln:5d}: {lines[ln - 1]}{note}")
        prev = ln
    text = "\n".join(out)
    if len(text) > max_chars:
        text = text[:max_chars] + "\n   ... (truncated)"
    return text
