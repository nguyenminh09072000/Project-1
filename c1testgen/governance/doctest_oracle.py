"""Oracle độc lập từ docstring: ví dụ `>>> biểu thức` + kết quả mong đợi.

Với mỗi ví dụ hợp lệ (chạy trên mã đúng cho kết quả khớp), tìm trong bộ test các assertion
`assert <cùng biểu thức> == <literal>` và so literal. Đếm số ví dụ được test chạm tới và số mâu thuẫn.
"""
from __future__ import annotations

import ast
import doctest
import importlib
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Example:
    expr: str
    want: object
    key: str


def collect_examples(module: str, src_root: Path) -> list[Example]:
    sys.path.insert(0, str(src_root))
    try:
        for m in [k for k in sys.modules if k == module.split(".")[0] or k.startswith(module.split(".")[0] + ".")]:
            del sys.modules[m]
        mod = importlib.import_module(module)
    finally:
        sys.path.pop(0)
    out: list[Example] = []
    seen = set()
    for obj in [mod, *[v for v in vars(mod).values() if callable(v) and getattr(v, "__module__", None) == module]]:
        doc = getattr(obj, "__doc__", None)
        if not doc:
            continue
        for ex in doctest.DocTestParser().get_examples(doc):
            want = ex.want.strip()
            if not want or ex.exc_msg or "\n" in ex.source.strip():
                continue
            try:
                expr_ast = ast.parse(ex.source.strip(), mode="eval")
                want_val = ast.literal_eval(want)
                got = eval(compile(expr_ast, "<doctest>", "eval"), dict(vars(mod)))
            except Exception:
                continue
            if got != want_val or type(got) is not type(want_val):
                continue
            key = ast.dump(expr_ast.body)
            if key not in seen:
                seen.add(key)
                out.append(Example(ex.source.strip(), want_val, key))
    return out


def check_suite(examples: list[Example], test_files: list[Path]) -> dict:
    by_key = {e.key: e for e in examples}
    touched, contradicted = set(), set()
    for f in test_files:
        try:
            tree = ast.parse(f.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Assert) and isinstance(n.test, ast.Compare) and len(n.test.ops) == 1 \
                    and isinstance(n.test.ops[0], ast.Eq):
                for call, lit in ((n.test.left, n.test.comparators[0]), (n.test.comparators[0], n.test.left)):
                    key = ast.dump(call)
                    if key in by_key:
                        try:
                            val = ast.literal_eval(lit)
                        except Exception:
                            continue
                        touched.add(key)
                        e = by_key[key]
                        if val != e.want or type(val) is not type(e.want):
                            contradicted.add(key)
    return dict(examples=len(examples), touched=len(touched), contradicted=len(contradicted))
