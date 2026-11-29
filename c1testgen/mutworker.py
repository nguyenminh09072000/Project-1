"""Persistent worker for the fast mutation engine (runs inside the work dir).

    python -m c1testgen.mutworker <workdir> <module_rel_path> <mutants.json> <start>

For each mutant i >= start: write the mutated module to disk, drop every module
loaded from the work dir out of ``sys.modules`` (the same trick mutmut uses for
its in-process "hammett" mode), run pytest in-process and print one JSON line
``{"i": i, "rc": <pytest exit code>, "t": seconds}``. ``start == -1`` first runs
the unmodified module (baseline). The parent process enforces timeouts by
killing this worker, so infinite loops created by a mutant are handled there.
The original module source is always restored on exit.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True


def main() -> int:
    workdir, rel, mutants_file, start = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], int(sys.argv[4])
    import pytest

    target = workdir / rel
    original = target.read_text(encoding="utf-8")
    mutants = json.loads(Path(mutants_file).read_text(encoding="utf-8"))
    # packages of the project under test + test modules must be re-imported each run.
    # Match by name *and* by real path (Windows may report 8.3 short paths).
    pkgs = {p.name for p in (workdir / "src").iterdir() if p.is_dir()}
    root = os.path.normcase(os.path.realpath(workdir))
    args = [str(workdir / "tests"), "-x", "-q", "-p", "no:cacheprovider", "--assert=plain",
            "--import-mode=importlib", "--rootdir", str(workdir / "tests")]

    def purge() -> None:
        for name, mod in list(sys.modules.items()):
            f = getattr(mod, "__file__", None)
            if name.split(".")[0] in pkgs or name.startswith(("test_", "tests.")) or (
                    f and os.path.normcase(os.path.realpath(f)).startswith(root)):
                del sys.modules[name]

    def run_tests() -> int:
        purge()
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            rc = pytest.main(args)
        return int(rc)

    try:
        indices = ([-1] if start < 0 else []) + list(range(max(start, 0), len(mutants)))
        for i in indices:
            target.write_text(original if i < 0 else mutants[i]["source"], encoding="utf-8")
            t0 = time.time()
            try:
                rc = run_tests()
            except BaseException:   # noqa: BLE001 - a mutant may raise anything at import
                rc = 99
            sys.__stdout__.write(json.dumps({"i": i, "rc": rc, "t": round(time.time() - t0, 3)}) + "\n")
            sys.__stdout__.flush()
    finally:
        target.write_text(original, encoding="utf-8")
    return 0


if __name__ == "__main__":
    os._exit(main())   # skip interpreter teardown (mutated modules may misbehave)
