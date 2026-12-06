"""Baseline: search-based test generation with Pynguin (DynaMOSA)."""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

from .config import Config, ModuleTarget
from .errors import scrub
from .execution import make_env, run


def generate(cfg: Config, target: ModuleTarget, rep: int) -> None:
    pc = cfg.pynguin
    out = cfg.results_dir / "tests" / f"rep{rep}" / "pynguin" / target.module_id
    work = cfg.work_dir / f"gen_pynguin_rep{rep}" / target.module_id
    for d in (out, work):
        if d.exists():
            shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    budget = int(pc.get("max_search_time", 300))
    seed = 1000 + rep
    cmd = [sys.executable, "-m", "pynguin",
           "--project-path", str(target.src_root),
           "--module-name", target.module,
           "--output-path", str(work),
           "--algorithm", str(pc.get("algorithm", "DYNAMOSA")),
           "--maximum-search-time", str(budget),
           "--assertion-generation", str(pc.get("assertion_generation", "MUTATION_ANALYSIS")),
           "--maximum_mutation_time", str(int(pc.get("max_mutation_time", -1))),
           "--subprocess_if_recommended", str(bool(pc.get("subprocess_if_recommended", True))),
           "--seed", str(seed),
           "-v", *[str(a) for a in pc.get("extra_args", [])]]
    env = make_env(target.src_root)
    env["PYNGUIN_DANGER_AWARE"] = "1"   # Pynguin executes the module under test
    print(f"  [{target.module}] pynguin (budget {budget}s, seed {seed})")
    t0 = time.time()
    # generous wall-clock limit: search budget + assertion generation / minimisation
    mut_budget = max(0, int(pc.get("max_mutation_time", -1)))
    r = run(cmd, work, env, timeout=budget * 3 + mut_budget + 900)
    dt = time.time() - t0
    (out / "pynguin.log").write_text(scrub(r.output[-200000:]), encoding="utf-8")
    produced = sorted(work.rglob("test_*.py"))
    for f in produced:
        shutil.copy2(f, out / f.name)
    meta = {"tool": "pynguin", "module": target.module, "project": target.project.name,
            "seed": seed, "search_budget_s": budget, "generation_seconds": round(dt, 1),
            "returncode": r.returncode, "timed_out": r.timed_out,
            "files": [f.name for f in produced], "llm_calls": 0, "cost_usd": 0.0}
    (out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    status = "ok" if produced else f"NO TESTS (rc={r.returncode}, see pynguin.log)"
    print(f"  [{target.module}] pynguin done in {dt:.0f}s: {status}")
