"""Null-mutant control for the fast mutation engine.

    python -m c1testgen.control [config.yaml]

Feeds the *unmodified* module to the persistent worker several times, as if it
were a mutant. Every such run must pass; a failure means the suite is sensitive
to being re-run in the same process, which would inflate its mutation score.
Writes ``results_dir/control.csv``.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from .config import ROOT, load_config
from .execution import make_env
from .mutation import _Worker, prepare_workdir

TOOLS = ["pynguin", "llm_zero", "llm_repair", "llm_cov", "llm_mut"]
COPIES = 3


def check(cfg, rep, tool, target, suite) -> dict:
    wd = prepare_workdir(target, suite, cfg.work_dir / "control" / f"rep{rep}" / tool / target.module)
    rel = (wd / "src" / target.rel_path).relative_to(wd).as_posix()
    original = (wd / rel).read_text(encoding="utf-8")
    mutants = wd / "null.json"
    mutants.write_text(json.dumps([{"source": original}] * COPIES), encoding="utf-8")
    env = make_env(wd / "src")
    env["PYTHONPATH"] = str(wd / "src") + os.pathsep + str(ROOT)
    worker = _Worker(wd, rel, mutants, -1, env)
    codes = []
    try:
        for _ in range(COPIES + 1):
            msg = worker.next(300)
            if msg is None:
                break
            codes.append(msg["rc"])
    except Exception:  # noqa: BLE001 - a hang counts as a failed control
        pass
    finally:
        worker.kill()
    ok = len(codes) == COPIES + 1 and not any(codes)
    return {"rep": rep, "tool": tool, "module": target.module, "ok": int(ok), "return_codes": codes}


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    cfg = load_config(argv[0] if argv else ROOT / "config_v2.yaml")
    targets = {t.module: t for t in cfg.targets()}
    todo = [(int(r.name[3:]), tool, targets[d.name], d / "_cleaned")
            for r in sorted((cfg.results_dir / "tests").glob("rep*")) for tool in TOOLS
            for d in sorted((r / tool).glob("*"))
            if d.name in targets and any((d / "_cleaned").glob("test_*.py"))]
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda item: check(cfg, *item), todo))
    with (cfg.results_dir / "control.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for tool in TOOLS:
        mine = [r for r in rows if r["tool"] == tool]
        print(f"[control] {tool}: {sum(r['ok'] for r in mine)}/{len(mine)} suites pass the null mutant")
    for r in rows:
        if not r["ok"]:
            print(f"[control]   FAIL rep{r['rep']} {r['tool']} {r['module']} {r['return_codes']}")


if __name__ == "__main__":
    main()
