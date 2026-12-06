"""P4: mở rộng thí nghiệm bug (thêm bộ bug, 8 module) với ngân sách lượt gọi có kiểm soát.

    python -m c1testgen.bugs_v3 select --set b
    python -m c1testgen.bugs_v3 gen --set b --reps 2 --max-calls 8     # thoát mã 75 nếu hết hạn mức
    python -m c1testgen.bugs_v3 pynguin --set b
    python -m c1testgen.bugs_v3 judge --set b
Bộ "a" là thí nghiệm gốc (results_v2/bugs), được chép sang results_v3/sets/a để chấm lại và lưu danh sách test.
"""
from __future__ import annotations

import argparse
import dataclasses
import shutil
import sys

from . import bugs
from .config import ROOT, load_config
from .llm_cli import QuotaExceeded

ALL_MODULES = ["string_utils.validation", "string_utils.manipulation", "flutils.strutils", "flutils.namedtupleutils",
               "toolz.itertoolz", "toolz.dicttoolz", "boltons.mathutils", "boltons.strutils"]
SETS = {"a": dict(seed=2026, per_module=5), "b": dict(seed=7001, per_module=4), "c": dict(seed=9001, per_module=4)}
EXIT_QUOTA = 75


def set_cfg(cfg, name: str):
    d = ROOT / "results_v3" / "sets" / name
    d.mkdir(parents=True, exist_ok=True)
    if name == "a" and not (d / "bugs").exists():
        shutil.copytree(cfg.results_dir / "bugs", d / "bugs")
    bugs.SEED, bugs.BUGS_PER_MODULE = SETS[name]["seed"], SETS[name]["per_module"]
    return dataclasses.replace(cfg, results_dir=d, work_dir=cfg.work_dir / f"v3_{name}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["select", "gen", "pynguin", "judge"])
    ap.add_argument("--set", default="b", choices=list(SETS))
    ap.add_argument("--config", default="config_v2.yaml")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--max-calls", type=int, default=8)
    a = ap.parse_args(argv)
    base = load_config(a.config)
    cfg = set_cfg(base, a.set)
    modules = bugs.MODULES if a.set == "a" else ALL_MODULES
    targets = cfg.targets(modules)
    if a.cmd == "select":
        for t in targets:
            bugs.select_bugs(cfg, t)
    elif a.cmd == "gen":
        made = 0
        try:
            for rep in range(a.reps):
                for t in targets:
                    if not bugs.select_bugs(cfg, t):
                        continue
                    for cond in ("llm_code", "llm_spec"):
                        f = cfg.results_dir / "bugs" / "tests" / f"rep{rep}" / cond / t.module
                        if any(f.glob("test_*.py")):
                            continue
                        if made >= a.max_calls:
                            print(f"[v3] đạt trần {a.max_calls} lượt gọi trong lô này")
                            return 0
                        bugs.generate_llm(cfg, t, cond, rep)
                        made += 1
        except QuotaExceeded as e:
            print(f"[v3] HẾT HẠN MỨC: {str(e)[:200]}")
            return EXIT_QUOTA
        print(f"[v3] xong bộ {a.set}: {made} lượt gọi trong lô")
    elif a.cmd == "pynguin":
        for t in targets:
            if bugs.select_bugs(cfg, t):
                bugs.generate_pynguin(cfg, t)
    else:
        bugs.judge(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
