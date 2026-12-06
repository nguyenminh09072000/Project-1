"""K0: quét bí mật và thông tin cá nhân trong mã trước khi gửi ra dịch vụ ngoài."""
from __future__ import annotations

import re
from pathlib import Path

PATTERNS = {
    "anthropic-key": re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    "openai-key": re.compile(r"sk-[A-Za-z0-9]{32,}"),
    "aws-key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github-token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "private-key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "password-literal": re.compile(r"(?i)(password|passwd|secret|api[_-]?key|token)\s*=\s*['\"][^'\"\s]{8,}['\"]"),
    "windows-user-path": re.compile(r"[A-Za-z]:\\Users\\[^\\\s'\"]+"),
    "email": re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
}


def scan_text(text: str) -> dict[str, int]:
    return {k: len(p.findall(text)) for k, p in PATTERNS.items() if p.search(text)}


def scan_files(paths: list[Path]) -> dict[str, dict[str, int]]:
    out = {}
    for p in paths:
        hits = scan_text(p.read_text(encoding="utf-8", errors="replace"))
        if hits:
            out[str(p)] = hits
    return out
