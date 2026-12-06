"""Thí nghiệm "TDD": AI viết test CHỈ từ chữ ký và docstring (không thấy cài đặt), trước khi có code.

    python -m c1testgen.tdd gen --reps 3 --max-calls 12     # sinh test (thoát mã 75 nếu hết hạn mức)
    python -m c1testgen.tdd install                          # chép test sang các bộ bug để chấm
    python -m c1testgen.tdd judge                            # chấm trên mã đúng và các bản cài bug
Test không phụ thuộc bug nên một bộ test dùng lại cho mọi bộ bug.
"""
from __future__ import annotations

import argparse
import ast
import random
import shutil
import sys

from .bugs_v3 import ALL_MODULES, EXIT_QUOTA, set_cfg
from . import bugs
from .config import ROOT, load_config
from .governance.review import spec_text
from .llm import Conversation, LLMRefusal, extract_code
from .llm_cli import CliClient, QuotaExceeded

TDD_SYSTEM = """\
You are an expert Python test engineer practising test-driven development. You write pytest unit tests \
BEFORE the implementation exists. You are given only the public API documentation of a module (signatures \
and docstrings). The implementation is hidden and may not exist yet.

Rules:
- Derive every expected value and exception strictly from the documentation. Never guess behaviour the \
documentation does not state; skip cases where the documentation is ambiguous.
- Use pytest. Import only the standard library, pytest and the package under test, by its full dotted name.
- Tests must be deterministic and independent: no network, no sleeping, no writing outside pytest's tmp_path.
- Prefer many small focused tests (test_<function>_<case>) with exact assertions; cover documented normal \
cases, boundaries, invalid inputs and documented errors.
- Reply with exactly one ```python fenced block containing a complete test file, and nothing else."""

OUT = ROOT / "results_v3" / "tdd"


def corrupt_source(source: str, frac: float, seed: int = 11) -> str:
    """Làm sai tài liệu: xoay vòng docstring giữa một tỉ lệ `frac` các hàm công khai có docstring."""
    tree = ast.parse(source)
    nodes = []
    for node in tree.body:
        for n in [node] + (list(node.body) if isinstance(node, ast.ClassDef) else []):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_") and ast.get_docstring(n):
                nodes.append(n)
    k = max(2, round(frac * len(nodes))) if frac > 0 else 0
    chosen = random.Random(seed).sample(nodes, min(k, len(nodes)))
    docs = [ast.get_docstring(n, clean=False) for n in chosen]
    for n, d in zip(chosen, docs[1:] + docs[:1]):
        n.body[0].value = ast.Constant(d)
    return ast.unparse(tree)


def gen(cfg, reps: int, max_calls: int, frac: float = 0.0) -> int:
    tool = "llm_tdd" if frac == 0 else f"llm_tdd_c{round(frac * 100)}"
    made = 0
    try:
        for rep in range(reps):
            for t in cfg.targets(ALL_MODULES):
                d = OUT / "tests" / f"rep{rep}" / tool / t.module
                f = d / f"test_{t.module.replace('.', '_')}_tdd.py"
                if f.exists():
                    continue
                if made >= max_calls:
                    print("[tdd] đạt trần lượt gọi của lô")
                    return 0
                d.mkdir(parents=True, exist_ok=True)
                src = t.file.read_text(encoding="utf-8")
                spec = spec_text(corrupt_source(src, frac) if frac else src, max_chars=60000)
                prompt = (f"Module under test: `{t.module}`. Import it as `import {t.module}` or "
                          f"`from {t.module} import ...`.\n\n<documentation>\n{spec}\n</documentation>\n\n"
                          "Write a complete pytest test file for this module from the documentation alone.")
                client = CliClient(cfg.llm, cfg.pricing, d / "calls.jsonl")
                try:
                    text = client.send(Conversation(TDD_SYSTEM), prompt, tool)
                except LLMRefusal as e:
                    print(f"[tdd] {t.module}: {e}")
                    continue
                f.write_text(extract_code(text), encoding="utf-8")
                made += 1
                print(f"[tdd] rep{rep} {t.module}: done")
    except QuotaExceeded as e:
        print("[tdd] HẾT HẠN MỨC", str(e)[:200])
        return EXIT_QUOTA
    return 0


def install(cfg) -> None:
    for name in ("a", "b", "c"):
        c = set_cfg(cfg, name)
        for rep_dir in sorted((OUT / "tests").glob("rep*")):
            for mod_dir in sorted(rep_dir.glob("llm_tdd*/*")):
                if not (c.results_dir / "bugs" / "sources" / mod_dir.name / "bugs.json").exists():
                    continue
                dest = c.results_dir / "bugs" / "tests" / rep_dir.name / mod_dir.parent.name / mod_dir.name
                shutil.rmtree(dest, ignore_errors=True)
                dest.mkdir(parents=True)
                for f in mod_dir.glob("test_*.py"):
                    shutil.copy2(f, dest / f.name)


def judge(cfg) -> None:
    for name in ("a", "b", "c"):
        c = set_cfg(cfg, name)
        bugs.judge(c, only_tools=sorted({p.name for p in (OUT / "tests").glob("rep*/llm_tdd*")}), suffix="_tdd")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["gen", "install", "judge"])
    ap.add_argument("--config", default="config_v2.yaml")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--max-calls", type=int, default=12)
    ap.add_argument("--corrupt", type=float, default=0.0, help="tỉ lệ hàm bị làm sai docstring (0.25, 0.5)")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    if a.cmd == "gen":
        return gen(cfg, a.reps, a.max_calls, a.corrupt)
    (install if a.cmd == "install" else judge)(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
