"""K6: truy vết. Ghi nguồn gốc vào đầu file test và nhật ký JSONL cho mỗi lượt gọi."""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path

HEADER_RE = re.compile(r"^# c1-provenance: (\{.*\})\s*$")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def stamp_file(path: Path, model: str, prompt_sha: str, input_sha: str, stage: str, extra: dict | None = None) -> None:
    text = path.read_text(encoding="utf-8")
    text = "\n".join(ln for ln in text.splitlines() if not HEADER_RE.match(ln)) + "\n"
    meta = dict(model=model, prompt_sha=prompt_sha, input_sha=input_sha, stage=stage,
                ts=time.strftime("%Y-%m-%dT%H:%M:%S"), **(extra or {}))
    path.write_text(f"# c1-provenance: {json.dumps(meta, ensure_ascii=False)}\n" + text, encoding="utf-8")


def read_stamp(path: Path) -> dict | None:
    with path.open(encoding="utf-8") as f:
        first = f.readline()
    m = HEADER_RE.match(first)
    return json.loads(m.group(1)) if m else None


def log_call(log_path: Path, **fields) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **fields}, ensure_ascii=False) + "\n")
