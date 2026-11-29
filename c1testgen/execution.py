"""Running pytest on a generated test suite and cleaning failing tests.

All tools (LLM and Pynguin) go through the same functions here, so the
evaluation procedure is identical for every suite.
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

PYTEST_BASE = ["-q", "-p", "no:cacheprovider", "-p", "pytest_timeout", "--tb=short",
               "-o", "junit_family=xunit1", "-W", "ignore::DeprecationWarning"]


def make_env(src_root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(src_root)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"            # Windows: avoid cp1252 crashes on unicode output
    # faster pytest start-up (matters for mutation testing): load only the plugin we need
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    # put the interpreter's Scripts/bin dir first so `python` resolves to this venv
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    return env


@dataclass
class RunResult:
    returncode: int
    output: str
    timed_out: bool = False


def _kill_tree(p: subprocess.Popen) -> None:
    """Kill a process *and its children* (subprocess.kill only kills the parent; on
    Windows a surviving child keeps the output pipe open and communicate() hangs)."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        import signal
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    p.kill()


def run(cmd: list[str], cwd: Path, env: dict[str, str], timeout: float) -> RunResult:
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", **kw)
    try:
        out, _ = p.communicate(timeout=timeout)
        return RunResult(p.returncode, out or "")
    except subprocess.TimeoutExpired:
        _kill_tree(p)
        try:
            out, _ = p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            out = ""
        return RunResult(-1, (out or "") + "\n[TIMEOUT]", timed_out=True)


@dataclass
class TestOutcome:
    file_stem: str
    classes: list[str]
    name: str              # function name without parametrization
    nodeid: str
    status: str            # passed | failed | error | skipped
    message: str = ""


@dataclass
class PytestResult:
    outcomes: list[TestOutcome] = field(default_factory=list)
    output: str = ""
    returncode: int = 0
    timed_out: bool = False

    @property
    def passed(self) -> int:
        return sum(o.status == "passed" for o in self.outcomes)

    @property
    def failed(self) -> list[TestOutcome]:
        return [o for o in self.outcomes if o.status in ("failed", "error")]

    @property
    def total(self) -> int:
        return sum(o.status != "skipped" for o in self.outcomes)

    @property
    def collection_error(self) -> bool:
        # rc 2 = interrupted (collection errors), 4 = usage error, 5 = no tests collected
        return self.returncode in (2, 3, 4) or (self.returncode != 0 and not self.outcomes)


def _parse_junit(path: Path, test_stems: set[str]) -> list[TestOutcome]:
    if not path.exists():
        return []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        return []
    out = []
    for tc in root.iter("testcase"):
        classname = tc.get("classname", "")
        name = tc.get("name", "")
        parts = classname.split(".") if classname else []
        stem, classes = "", []
        for i, part in enumerate(parts):
            if part in test_stems:
                stem, classes = part, parts[i + 1:]
                break
        status, msg = "passed", ""
        for child in tc:
            if child.tag in ("failure", "error"):
                status = "failed" if child.tag == "failure" else "error"
                msg = (child.get("message") or "") + "\n" + (child.text or "")
            elif child.tag == "skipped":
                # an expected failure that did fail (xfailed) is a passing test
                # (Pynguin encodes "raises X" checks as @pytest.mark.xfail(strict=True))
                status = "passed" if child.get("type") == "pytest.xfail" else "skipped"
        base = re.sub(r"\[.*\]$", "", name)
        out.append(TestOutcome(stem, classes, base, f"{classname}::{name}", status, msg))
    return out


def run_pytest(test_dir: Path, src_root: Path, junit: Path, test_timeout: int = 10,
               suite_timeout: int = 600, files: list[Path] | None = None,
               prefix: list[str] | None = None) -> PytestResult:
    """Run pytest on ``test_dir`` (or the given files). ``prefix`` lets callers
    wrap the run, e.g. with ``coverage run``."""
    files = files or sorted(test_dir.glob("test_*.py"))
    if not files:
        return PytestResult(returncode=5, output="no test files")
    junit.parent.mkdir(parents=True, exist_ok=True)
    if junit.exists():
        junit.unlink()
    runner = prefix or [sys.executable]
    cmd = [*runner, "-m", "pytest", *[str(f) for f in files], *PYTEST_BASE,
           f"--junitxml={junit}", f"--timeout={test_timeout}", "--rootdir", str(test_dir)]
    r = run(cmd, test_dir, make_env(src_root), suite_timeout)
    outcomes = _parse_junit(junit, {f.stem for f in files})
    return PytestResult(outcomes, r.output, r.returncode, r.timed_out)


# --------------------------------------------------------------------------
# Removing failing tests from a file (keeps comments/formatting of the rest)
# --------------------------------------------------------------------------

def _node_start(node: ast.AST) -> int:
    decos = getattr(node, "decorator_list", [])
    return min([node.lineno] + [d.lineno for d in decos])


def remove_tests(path: Path, to_remove: set[tuple[tuple[str, ...], str]]) -> int:
    """Remove test functions/methods. ``to_remove`` holds (class_path, func_name).
    Returns the number of definitions removed."""
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    spans: list[tuple[int, int]] = []

    def visit(body: list[ast.stmt], classes: tuple[str, ...]) -> bool:
        """Collect spans; returns True if every test def in body got removed."""
        removed_here = 0
        defs = 0
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("test"):
                    defs += 1
                if (classes, node.name) in to_remove:
                    spans.append((_node_start(node), node.end_lineno))
                    removed_here += 1
            elif isinstance(node, ast.ClassDef):
                before = len(spans)
                all_gone = visit(node.body, classes + (node.name,))
                if all_gone and len(spans) > before:
                    # drop the whole class instead of leaving an empty body
                    del spans[before:]
                    spans.append((_node_start(node), node.end_lineno))
        return defs > 0 and removed_here == defs

    visit(tree.body, ())
    if not spans:
        return 0
    for start, end in sorted(spans, reverse=True):
        del lines[start - 1:end]
    new_src = "".join(lines)
    try:
        ast.parse(new_src)
    except SyntaxError:
        # e.g. a class whose remaining body was only a removed method + docstring
        new_src = ast.unparse(_remove_via_ast(tree, to_remove))
    path.write_text(new_src, encoding="utf-8")
    return len(spans)


def _remove_via_ast(tree: ast.Module, to_remove) -> ast.Module:
    def filt(body, classes):
        out = []
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and (classes, n.name) in to_remove:
                continue
            if isinstance(n, ast.ClassDef):
                n.body = filt(n.body, classes + (n.name,)) or [ast.Pass()]
            out.append(n)
        return out
    tree.body = filt(tree.body, ())
    return tree


def count_test_defs(path: Path) -> int:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return 0
    return sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")
               for n in ast.walk(tree))


@dataclass
class CleanReport:
    tests_raw: int = 0            # test cases collected/executed in the first run
    passed_raw: int = 0           # passing in the first run
    dropped_files: list[str] = field(default_factory=list)
    removed_tests: int = 0
    tests_final: int = 0


def clean_suite(test_dir: Path, src_root: Path, scratch: Path, test_timeout: int = 10,
                suite_timeout: int = 600, rounds: int = 4) -> CleanReport:
    """Make the suite green: drop files that do not even import, then iteratively
    remove failing (or flaky) tests. Applied identically to every tool."""
    rep = CleanReport()
    files = sorted(test_dir.glob("test_*.py"))
    # 1. files that do not compile/collect on their own are dropped
    for f in files:
        try:
            ast.parse(f.read_text(encoding="utf-8"))
        except SyntaxError:
            rep.dropped_files.append(f.name)
            f.unlink()
    first = True
    for i in range(rounds):
        files = sorted(test_dir.glob("test_*.py"))
        if not files:
            break
        res = run_pytest(test_dir, src_root, scratch / f"clean_{i}.xml", test_timeout, suite_timeout)
        if res.collection_error and not res.outcomes:
            # find which file(s) fail to collect by running them one by one
            bad = []
            for f in files:
                r1 = run_pytest(test_dir, src_root, scratch / f"collect_{f.stem}.xml", test_timeout,
                                suite_timeout, files=[f])
                if r1.collection_error and not r1.outcomes:
                    bad.append(f)
            for f in bad:
                rep.dropped_files.append(f.name)
                f.unlink()
            if bad:
                continue
        if first:
            rep.tests_raw = res.total
            rep.passed_raw = res.passed
            first = False
        failing = res.failed
        if res.timed_out:
            # suite-level timeout: everything that did not report is suspicious
            failing = [o for o in res.outcomes if o.status != "passed"]
        if not failing and not res.timed_out:
            # flakiness check: a second green run is required
            res2 = run_pytest(test_dir, src_root, scratch / f"clean_{i}_b.xml", test_timeout, suite_timeout)
            failing = res2.failed
            if not failing:
                rep.tests_final = res2.passed
                break
        by_file: dict[str, set] = {}
        for o in failing:
            by_file.setdefault(o.file_stem, set()).add((tuple(o.classes), o.name))
        removed = 0
        for f in files:
            if f.stem in by_file:
                removed += remove_tests(f, by_file[f.stem])
        rep.removed_tests += removed
        if removed == 0:
            # failures we cannot attribute (e.g. module-level errors): drop failing files
            stems = {o.file_stem for o in failing}
            for f in files:
                if f.stem in stems or not stems:
                    rep.dropped_files.append(f.name)
                    f.unlink()
    else:
        res = run_pytest(test_dir, src_root, scratch / "clean_final.xml", test_timeout, suite_timeout)
        rep.tests_final = res.passed if not res.failed else 0
    # remove files left without any test
    for f in sorted(test_dir.glob("test_*.py")):
        if count_test_defs(f) == 0:
            f.unlink()
    return rep
