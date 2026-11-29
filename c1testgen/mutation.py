"""Mutation testing.

Two engines, both based on **mutmut 2.x** mutation operators:

* ``mutmut`` – the official ``mutmut run`` CLI. One fresh pytest process per
  mutant; slow on Windows (process start-up of several seconds per mutant).
* ``fast``   – (default) the *same* mutants, generated with mutmut's own API
  (``mutmut.list_mutations`` / ``mutmut.mutate``), executed by a persistent
  worker process that re-imports the module under test for every mutant
  (the approach mutmut itself uses for its in-process runner). Infinite
  loops are handled by killing and restarting the worker (counted as killed
  by timeout, like mutmut's ``bad_timeout``).

Each run happens in an isolated work dir containing a *copy* of the sources
and of the suite. The set of mutants depends only on the module, so scores are
comparable across tools.
"""
from __future__ import annotations

import difflib
import json
import os
import queue
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import ROOT, ModuleTarget
from .execution import make_env, run

KILLED = {"ok_killed", "bad_timeout"}
SURVIVED = {"bad_survived", "ok_suspicious"}


@dataclass
class MutationResult:
    total: int = 0
    killed: int = 0
    survived: int = 0
    timeout: int = 0
    skipped: int = 0
    untested: int = 0
    error: str = ""
    engine: str = ""
    survivors: list[int] = field(default_factory=list)
    survivor_diffs: list[str] = field(default_factory=list)
    seconds: float = 0.0
    workdir: Path | None = None

    @property
    def score(self) -> float:
        denom = self.killed + self.survived
        return self.killed / denom if denom else 0.0

    def as_dict(self) -> dict:
        return {"mutants": self.total, "killed": self.killed, "survived": self.survived,
                "timeouts": self.timeout, "mutation_score": round(self.score, 4),
                "mutation_error": self.error[:200]}


def prepare_workdir(target: ModuleTarget, test_dir: Path, workdir: Path) -> Path:
    if workdir.exists():
        shutil.rmtree(workdir, ignore_errors=True)
    (workdir / "src").mkdir(parents=True)
    for pkg in target.project.packages:
        shutil.copytree(target.src_root / pkg, workdir / "src" / pkg,
                        ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(test_dir, workdir / "tests",
                    ignore=shutil.ignore_patterns("__pycache__", "*.xml", "_cleaned"))
    return workdir


def run_mutation(target: ModuleTarget, test_dir: Path, workdir: Path, engine: str = "fast",
                 **kw) -> MutationResult:
    if not any(test_dir.glob("test_*.py")):
        return MutationResult(error="empty suite", engine=engine)
    t0 = time.time()
    res = (run_mutmut if engine == "mutmut" else run_fast)(target, test_dir, workdir, **kw)
    res.engine = engine
    res.seconds = time.time() - t0
    return res


# ----------------------------------------------------------------- mutmut API
def generate_mutants(source: str, filename: str) -> list[dict]:
    """All mutants of ``source`` exactly as mutmut 2.x enumerates them."""
    from mutmut import ALL, Context, list_mutations, mutate

    ids = list_mutations(Context(source=source, filename=filename, mutation_id=ALL))
    out = []
    for mid in ids:
        mutated, n = mutate(Context(source=source, filename=filename, mutation_id=mid))
        if n:
            out.append({"line": mid.line_number + 1, "index": mid.index, "source": mutated})
    return out


def mutant_diff(original: str, mutated: str, filename: str) -> str:
    return "".join(difflib.unified_diff(original.splitlines(True), mutated.splitlines(True),
                                        filename, filename, n=2)).strip()


# ---------------------------------------------------------------- fast engine
class _Worker:
    def __init__(self, wd: Path, rel: str, mutants_file: Path, start: int, env: dict):
        cmd = [sys.executable, "-m", "c1testgen.mutworker", str(wd), rel, str(mutants_file), str(start)]
        self.p = subprocess.Popen(cmd, cwd=wd, env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.q: queue.Queue = queue.Queue()
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self):
        for line in self.p.stdout:
            line = line.strip()
            if line.startswith("{"):
                self.q.put(json.loads(line))
        self.q.put(None)   # EOF

    def next(self, timeout: float):
        return self.q.get(timeout=timeout)

    def kill(self):
        if self.p.poll() is None:
            self.p.kill()
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            pass


def run_fast(target: ModuleTarget, test_dir: Path, workdir: Path, startup_timeout: float = 300,
             timeout_factor: float = 10.0, min_timeout: float = 10.0) -> MutationResult:
    wd = prepare_workdir(target, test_dir, workdir)
    rel = (Path("src") / target.rel_path).as_posix()
    module_file = wd / rel
    original = module_file.read_text(encoding="utf-8")
    mutants = generate_mutants(original, rel)
    mfile = wd / "mutants.json"
    mfile.write_text(json.dumps(mutants), encoding="utf-8")
    env = make_env(wd / "src")
    env["PYTHONPATH"] = str(wd / "src") + os.pathsep + str(ROOT)   # ROOT: for c1testgen.mutworker

    res = MutationResult(total=len(mutants), workdir=wd)
    status: dict[int, str] = {}
    w = _Worker(wd, rel, mfile, -1, env)
    try:
        # baseline (original code) – must pass; also calibrates the timeout
        try:
            first = w.next(startup_timeout)
        except queue.Empty:
            first = None
        if not first or first["i"] != -1 or first["rc"] != 0:
            res.error = f"baseline run failed: {first}"
            return res
        per_mutant = max(min_timeout, first["t"] * timeout_factor + 2)
        i, fresh = 0, False
        while i < len(mutants):
            # a freshly (re)started worker first pays the interpreter/pytest start-up
            wait = per_mutant + (startup_timeout if fresh else 0)
            try:
                msg = w.next(wait)
            except queue.Empty:
                msg = "timeout"
            fresh = False
            if isinstance(msg, dict) and msg["i"] == i:
                status[i] = "survived" if msg["rc"] == 0 else "killed"
                i += 1
                continue
            # hung (timeout) or crashed worker: mutant i is detected; restart after it
            w.kill()
            status[i] = "timeout" if msg == "timeout" else "killed"
            module_file.write_text(original, encoding="utf-8")
            i += 1
            if i < len(mutants):
                w = _Worker(wd, rel, mfile, i, env)
                fresh = True
    finally:
        w.kill()
        module_file.write_text(original, encoding="utf-8")

    for k, st in sorted(status.items()):
        if st == "survived":
            res.survived += 1
            res.survivors.append(k)
            res.survivor_diffs.append(f"# mutant {k} (line {mutants[k]['line']})\n"
                                      + mutant_diff(original, mutants[k]["source"], rel))
        else:
            res.killed += 1
            res.timeout += st == "timeout"
    res.untested = res.total - len(status)
    (wd / "mutation_status.json").write_text(json.dumps(status), encoding="utf-8")
    return res


# -------------------------------------------------------------- mutmut CLI
def _read_cache(cache: Path, rel_module: str) -> MutationResult:
    res = MutationResult()
    con = sqlite3.connect(cache)
    try:
        rows = con.execute(
            "SELECT m.id, m.status, s.filename FROM Mutant m "
            "JOIN Line l ON m.line = l.id JOIN SourceFile s ON l.sourcefile = s.id").fetchall()
    finally:
        con.close()
    for mid, status, fname in rows:
        if Path(fname).as_posix() != rel_module:
            continue
        res.total += 1
        if status in KILLED:
            res.killed += 1
            if status == "bad_timeout":
                res.timeout += 1
        elif status in SURVIVED:
            res.survived += 1
            res.survivors.append(mid)
        elif status == "skipped":
            res.skipped += 1
        else:
            res.untested += 1
    return res


def run_mutmut(target: ModuleTarget, test_dir: Path, workdir: Path,
               timeout: int = 6 * 3600, max_diffs: int = 30) -> MutationResult:
    """Official ``mutmut run`` CLI (one pytest process per mutant)."""
    wd = prepare_workdir(target, test_dir, workdir)
    rel_module = (Path("src") / target.rel_path).as_posix()
    runner = ("python -m pytest -x -q -p no:cacheprovider -p pytest_timeout "
              "--assert=plain --timeout=30 tests")
    cmd = [sys.executable, "-m", "mutmut", "run", "--paths-to-mutate", rel_module,
           "--tests-dir", "tests", "--runner", runner, "--no-progress"]
    env = make_env(wd / "src")
    r = run(cmd, wd, env, timeout)
    cache = wd / ".mutmut-cache"
    if not cache.exists():
        return MutationResult(error=f"mutmut failed (rc={r.returncode}): {r.output[-500:]}", workdir=wd)
    res = _read_cache(cache, rel_module)
    res.workdir = wd
    if r.timed_out:
        res.error = "mutmut timed out; untested mutants ignored"
    elif res.total == 0:
        res.error = f"no mutants (rc={r.returncode}): {r.output[-300:]}"
    res.survivor_diffs = [show_mutant(wd, m) for m in res.survivors[:max_diffs]]
    return res


def show_mutant(workdir: Path, mutant_id: int) -> str:
    """Unified diff of one mutant (``mutmut show``)."""
    r = run([sys.executable, "-m", "mutmut", "show", str(mutant_id)], workdir,
            make_env(workdir / "src"), 120)
    return r.output.strip()
