"""Command line interface.

    python -m c1testgen setup                      # tải các dự án benchmark
    python -m c1testgen generate --tool llm        # sinh test bằng LLM (Claude)
    python -m c1testgen generate --tool pynguin    # sinh test bằng Pynguin
    python -m c1testgen evaluate                   # đo coverage + mutation score
    python -m c1testgen report                     # tổng hợp bảng + biểu đồ
    python -m c1testgen all                        # cả 4 bước
"""
from __future__ import annotations

import argparse
import sys
import traceback

from . import benchmarks, evaluate, llm_generator, pynguin_runner, report
from .config import load_config


def _generate(cfg, tools, modules, reps):
    for rep in reps:
        for t in cfg.targets(modules):
            for tool in tools:
                print(f"[generate] rep{rep} {tool} {t.module}")
                try:
                    if tool == "llm":
                        llm_generator.generate(cfg, t, rep)
                    elif tool == "pynguin":
                        pynguin_runner.generate(cfg, t, rep)
                    else:
                        raise ValueError(f"unknown tool {tool}")
                except KeyboardInterrupt:
                    raise
                except Exception:
                    print(f"[generate] FAILED rep{rep} {tool} {t.module}")
                    traceback.print_exc()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="c1testgen", description="C1: AI unit-test generation vs Pynguin")
    ap.add_argument("--config", default=None, help="đường dẫn config.yaml")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("setup")
    s.add_argument("--force", action="store_true")

    for name in ("generate", "all"):
        g = sub.add_parser(name)
        g.add_argument("--tool", nargs="+", default=["pynguin", "llm"], choices=["pynguin", "llm"])
        g.add_argument("--module", nargs="+", default=None, help="tên module hoặc tên dự án")
        g.add_argument("--reps", type=int, default=None, help="số lần lặp (mặc định theo config)")
        g.add_argument("--no-mutation", action="store_true")

    e = sub.add_parser("evaluate")
    e.add_argument("--tool", nargs="+", default=None, help="vd: pynguin llm_cov")
    e.add_argument("--module", nargs="+", default=None)
    e.add_argument("--no-mutation", action="store_true")
    e.add_argument("--jobs", type=int, default=None)

    sub.add_parser("report")

    a = ap.parse_args(argv)
    sys.stdout.reconfigure(line_buffering=True)   # progress visible when redirected to a log
    cfg = load_config(a.config)
    cfg.work_dir.mkdir(parents=True, exist_ok=True)

    if a.cmd == "setup":
        benchmarks.setup_all(cfg, a.force)
    elif a.cmd in ("generate", "all"):
        if a.cmd == "all":
            benchmarks.setup_all(cfg)
        reps = range(a.reps or int(cfg.evaluation.get("repetitions", 1)))
        if a.no_mutation:
            cfg.llm["mutation_rounds"] = 0
        _generate(cfg, a.tool, a.module, reps)
        if a.cmd == "all":
            evaluate.evaluate_all(cfg, modules=a.module, mutation=not a.no_mutation)
            report.build(cfg)
    elif a.cmd == "evaluate":
        evaluate.evaluate_all(cfg, a.tool, a.module, False if a.no_mutation else None, a.jobs)
    elif a.cmd == "report":
        report.build(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
