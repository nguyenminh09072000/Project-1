"""K5: rà soát tự động bằng model ở ngữ cảnh riêng ("model chấm").

Model chấm chỉ thấy chữ ký và docstring của module (đặc tả), KHÔNG thấy phần cài đặt và không thấy
prompt sinh test. Với mỗi test nó trả: correct / incorrect / unsure cho câu hỏi "assertion có đúng
theo tài liệu không". Kết quả được hiệu chỉnh trên tập test có nhãn khách quan từ thí nghiệm bug.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

from ..llm import Conversation, extract_code

REVIEW_SYSTEM = """\
You are an independent reviewer of unit tests. You are given the public API documentation of a Python \
module (signatures and docstrings only; the implementation is deliberately hidden) and several test \
functions. For each test decide whether its assertions match the behaviour DOCUMENTED in the \
docstrings.
- "correct": the expected values/exceptions agree with the documentation.
- "incorrect": at least one assertion contradicts the documentation or states a behaviour that the \
documentation makes clearly wrong (for example an off-by-one result, a wrong boolean, a wrong exception).
- "unsure": the documentation is not enough to decide.
Be strict: do not mark a test "correct" unless the documentation supports its expectations. \
Reply with exactly one ```json block: an object mapping each test id to {"verdict": "...", "reason": "<=15 words"}."""


def spec_text(source: str, max_chars: int = 24000) -> str:
    parts = []
    tree = ast.parse(source)
    for node in tree.body:
        nodes = [node] + (list(node.body) if isinstance(node, ast.ClassDef) else [])
        for n in nodes:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not n.name.startswith("_"):
                doc = ast.get_docstring(n)
                if not doc:
                    continue
                head = ast.unparse(n).split("\n")[0] if not isinstance(n, ast.ClassDef) else f"class {n.name}:"
                parts.append(f"{head}\n    \"\"\"{doc}\"\"\"")
    return "\n\n".join(parts)[:max_chars]


def extract_tests(path: Path) -> dict[str, str]:
    """tên test (không tham số) -> mã nguồn."""
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {}
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            seg = ast.get_source_segment(text, n) or ""
            out.setdefault(n.name, seg[:1800])
    return out


def review_batch(client, spec: str, tests: dict[str, str], purpose: str = "review") -> dict[str, dict]:
    body = "\n\n".join(f"### id: {k}\n```python\n{v}\n```" for k, v in tests.items())
    prompt = f"<documentation>\n{spec}\n</documentation>\n\n<tests>\n{body}\n</tests>\n\nReview every test id above."
    text = client.send(Conversation(REVIEW_SYSTEM), prompt, purpose)
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, flags=re.S)
    try:
        data = json.loads(m.group(1)) if m else json.loads(text)
    except ValueError:
        return {}
    res = {}
    for k in tests:
        v = data.get(k)
        if isinstance(v, dict) and v.get("verdict") in ("correct", "incorrect", "unsure"):
            res[k] = v
    return res
