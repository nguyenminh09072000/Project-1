"""Backend that calls Claude through the ``claude`` CLI (subscription login).

Same interface as :class:`c1testgen.llm.ClaudeClient`. Tools, settings files, MCP
servers and slash commands are disabled and the system prompt is replaced, so the
model only sees our prompts. Follow-up turns resume the same CLI session.

``ANTHROPIC_*`` environment variables are removed from the child process so the
CLI uses its own login rather than whatever the parent shell injected.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from .llm import ClaudeClient, Conversation, LLMRefusal, Usage


class QuotaExceeded(BaseException):
    """Plan limit reached: stop the whole run (not caught by per-module handlers)."""


def _find_cli() -> str:
    found = shutil.which("claude")
    if not found:
        raise RuntimeError("claude CLI not found on PATH")
    # on Windows prefer the native binary: .cmd wrappers mangle multi-line arguments
    native = Path(found).parent / "node_modules/@anthropic-ai/claude-code/bin/claude.exe"
    return str(native) if native.exists() else found


class CliClient(ClaudeClient):
    def __init__(self, cfg, pricing, log_path: Path | None = None):
        self.model = cfg.get("model", "claude-haiku-5-5")
        self.effort = cfg.get("effort", "medium")
        self.price = pricing.get(self.model)
        self.timeout = int(cfg.get("cli_timeout", 900))
        self.usage = Usage()
        self.log_path = log_path
        self.exe = _find_cli()
        self.cwd = Path(tempfile.gettempdir()) / "c1testgen_cli"   # neutral directory
        self.cwd.mkdir(parents=True, exist_ok=True)
        self.last_stop_reason = ""

    def send(self, conv: Conversation, user_text: str, purpose: str = "") -> str:
        cmd = [self.exe, "-p", "--model", self.model, "--effort", self.effort,
               "--system-prompt", conv.system, "--tools", "", "--setting-sources", "",
               "--strict-mcp-config", "--disable-slash-commands", "--output-format", "json"]
        if conv.session_id:
            cmd += ["--resume", conv.session_id]
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("ANTHROPIC_")}
        for attempt in range(3):
            t0 = time.time()
            p = subprocess.run(cmd, input=user_text, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", cwd=self.cwd, env=env,
                               timeout=self.timeout)
            seconds = time.time() - t0
            try:
                data = json.loads(p.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                data = {"is_error": True, "result": (p.stdout + p.stderr)[-500:]}
            if not data.get("is_error"):
                break
            err = str(data.get("result") or data.get("errors") or data.get("subtype"))
            if any(s in err.lower() for s in ("usage limit", "rate limit", "limit reached",
                                              "hit your limit", "/login")):
                raise QuotaExceeded(err)
            if attempt == 2:
                raise RuntimeError(f"claude CLI failed: {err}")
            time.sleep(20 * (attempt + 1))
        self._record(data, seconds, purpose)
        self.last_stop_reason = data.get("stop_reason") or ""
        if self.last_stop_reason == "refusal":
            raise LLMRefusal("model refused")
        conv.session_id = data.get("session_id")
        text = data.get("result") or ""
        if self.last_stop_reason == "max_tokens":
            text += "\n# [truncated: max_tokens reached]"
        return text

    def _record(self, data: dict, seconds: float, purpose: str) -> None:
        u = data.get("usage") or {}
        values = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0),
                  "cache_read": u.get("cache_read_input_tokens", 0),
                  "cache_write": u.get("cache_creation_input_tokens", 0)}
        self.usage.calls += 1
        self.usage.input_tokens += values["input"]
        self.usage.output_tokens += values["output"]
        self.usage.cache_read_tokens += values["cache_read"]
        self.usage.cache_write_tokens += values["cache_write"]
        self.usage.seconds += seconds
        if self.log_path:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"purpose": purpose, "model": self.model,
                                    "stop_reason": data.get("stop_reason"),
                                    "seconds": round(seconds, 2), **values}) + "\n")
