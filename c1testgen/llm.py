"""Thin wrapper around the Anthropic Python SDK with usage/cost accounting."""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import anthropic

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class LLMRefusal(RuntimeError):
    pass


@dataclass
class Usage:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    seconds: float = 0.0

    def cost(self, price: dict[str, float] | None) -> float:
        if not price:
            return 0.0
        return (self.input_tokens * price.get("input", 0)
                + self.output_tokens * price.get("output", 0)
                + self.cache_read_tokens * price.get("cache_read", 0)
                + self.cache_write_tokens * price.get("cache_write", 0)) / 1e6

    def as_dict(self) -> dict[str, Any]:
        return dict(self.__dict__)


@dataclass
class Conversation:
    """Append-only conversation (keeps assistant content blocks unchanged so that
    thinking blocks stay valid and the prompt-cache prefix stays stable)."""
    system: str
    messages: list[dict[str, Any]] = field(default_factory=list)
    session_id: str | None = None   # used by the CLI backend


class ClaudeClient:
    def __init__(self, cfg: dict[str, Any], pricing: dict[str, Any], log_path: Path | None = None):
        self.model = cfg.get("model", "claude-opus-5-5")
        self.effort = cfg.get("effort", "medium")
        self.max_tokens = int(cfg.get("max_tokens", 32000))
        self.fallbacks = cfg.get("fallbacks", "default")
        self.price = pricing.get(self.model)
        self.client = anthropic.Anthropic(max_retries=6)
        self.usage = Usage()
        self.log_path = log_path

    def send(self, conv: Conversation, user_text: str, purpose: str = "") -> str:
        """Append a user turn, call Claude, append the assistant turn, return its text."""
        conv.messages.append({"role": "user", "content": user_text})
        kwargs: dict[str, Any] = dict(
            model=self.model,
            max_tokens=self.max_tokens,
            system=[{"type": "text", "text": conv.system}],
            messages=conv.messages,
            output_config={"effort": self.effort},
            cache_control={"type": "ephemeral"},   # automatic prompt caching of the prefix
        )
        if self.fallbacks:
            kwargs["betas"] = [FALLBACK_BETA]
            kwargs["fallbacks"] = self.fallbacks
        t0 = time.time()
        try:
            with self.client.beta.messages.stream(**kwargs) as stream:
                msg = stream.get_final_message()
        except anthropic.BadRequestError:
            conv.messages.pop()
            raise
        dt = time.time() - t0
        self._account(msg, dt, purpose)
        if msg.stop_reason == "refusal":
            conv.messages.pop()
            cat = getattr(getattr(msg, "stop_details", None), "category", None)
            raise LLMRefusal(f"model refused ({cat})")
        conv.messages.append({"role": "assistant", "content": msg.content})
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        if msg.stop_reason == "max_tokens":
            text += "\n# [truncated: max_tokens reached]"
        return text

    def _account(self, msg, seconds: float, purpose: str) -> None:
        u = msg.usage
        self.usage.calls += 1
        self.usage.input_tokens += u.input_tokens or 0
        self.usage.output_tokens += u.output_tokens or 0
        self.usage.cache_read_tokens += getattr(u, "cache_read_input_tokens", 0) or 0
        self.usage.cache_write_tokens += getattr(u, "cache_creation_input_tokens", 0) or 0
        self.usage.seconds += seconds
        if self.log_path:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "purpose": purpose, "model": getattr(msg, "model", self.model),
                    "stop_reason": msg.stop_reason, "seconds": round(seconds, 2),
                    "input": u.input_tokens, "output": u.output_tokens,
                    "cache_read": getattr(u, "cache_read_input_tokens", 0),
                    "cache_write": getattr(u, "cache_creation_input_tokens", 0),
                    "request_id": getattr(msg, "_request_id", None)}) + "\n")


_CODE_RE = re.compile(r"```(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL)


def extract_code(text: str) -> str:
    """Return the largest fenced Python block (or the raw text if none)."""
    blocks = _CODE_RE.findall(text)
    if blocks:
        return max(blocks, key=len).strip() + "\n"
    # unterminated fence (truncated output)
    if "```" in text:
        return text.split("```", 1)[1].split("\n", 1)[-1].strip() + "\n"
    return text.strip() + "\n"
