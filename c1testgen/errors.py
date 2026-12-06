"""Classify why a generated test (file) fails, and scrub local paths from logs."""
from __future__ import annotations

import re
import tempfile
from pathlib import Path

from .config import ROOT

# category -> Vietnamese label used in the report
LABELS = {
    "syntax_error": "Lỗi cú pháp",
    "import_error": "Lỗi import",
    "missing_api": "Gọi thuộc tính/API không tồn tại",
    "undefined_name": "Dùng tên chưa định nghĩa",
    "wrong_signature": "Sai tham số khi gọi hàm",
    "fixture_error": "Fixture không tồn tại",
    "wrong_value": "Giá trị kỳ vọng không khớp",
    "missing_exception": "Kỳ vọng ngoại lệ nhưng không ném",
    "wrong_message": "Sai thông điệp ngoại lệ",
    "unexpected_exception": "Ngoại lệ không lường trước",
    "xpass_strict": "xfail nhưng lại pass",
    "timeout": "Quá thời gian",
    "flaky": "Không ổn định (flaky)",
    "other": "Khác",
}


def classify(message: str) -> str:
    """Map a pytest failure message (or collection output) to a category."""
    m = message or ""
    # the exception raised is on the first lines / the "E " lines of a traceback
    head = "\n".join([*m.strip().splitlines()[:3],
                      *[ln for ln in m.splitlines() if ln.startswith("E ")][:4]])
    rules = [
        ("timeout", r"Failed: Timeout|\+ Timeout \+|\[TIMEOUT\]"),
        ("xpass_strict", r"XPASS\(strict\)"),
        ("syntax_error", r"SyntaxError|IndentationError"),
        ("import_error", r"ModuleNotFoundError|ImportError|cannot import name"),
        ("fixture_error", r"fixture '.*' not found"),
        ("missing_exception", r"DID NOT RAISE"),
        ("wrong_message", r"Regex pattern did not match|Pattern not found"),
        ("wrong_value", r"AssertionError|^assert |\nE\s+assert "),
        ("undefined_name", r"NameError"),
        ("missing_api", r"AttributeError:.*has no attribute"),
        ("wrong_signature", r"TypeError:.*(argument|positional|keyword|parameter)"),
        ("unexpected_exception", r"\w+(Error|Exception|Warning|Iteration|Interrupt)\b"),
    ]
    for name, pattern in rules:
        if re.search(pattern, head):
            return name
    for name, pattern in rules[:5]:
        if re.search(pattern, m):
            return name
    return "other"


def scrub(text: str) -> str:
    """Replace machine-specific paths (which contain the user name)."""
    pairs = [(str(ROOT), "<project>"), (tempfile.gettempdir(), "<tmp>"), (str(Path.home()), "<home>")]
    for real, alias in pairs:
        for variant in (real.replace("\\", "\\\\"), real, real.replace("\\", "/")):
            text = re.sub(re.escape(variant), lambda _m: alias, text, flags=re.IGNORECASE)
    return re.sub(r"(?i)([A-Z]:[\\/]+Users[\\/]+)[^\\/\"']+", r"\1<user>", text)
