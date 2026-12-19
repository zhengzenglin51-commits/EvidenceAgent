from __future__ import annotations

import json
import re
from typing import Any

import httpx

from . import config


class LLMError(RuntimeError):
    pass


def parse_json_object(text: str) -> dict:
    text = (text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        l, r = text.find("{"), text.rfind("}")
        if l >= 0 and r > l:
            return json.loads(text[l : r + 1])
        raise


class DeepSeekClient:
    """Minimal OpenAI-compatible JSON chat client. No secrets are logged."""

    def __init__(self, api_key: str | None = None, base_url: str | None = None, model: str | None = None):
        st = config.deepseek_settings()
        self.api_key = (api_key if api_key is not None else st["api_key"]).strip()
        self.base_url = (base_url or st["base_url"]).rstrip("/")
        self.model = model or st["model"]

    def chat_json(self, system: str, user: str, timeout: float = 60.0) -> dict[str, Any]:
        if not self.api_key:
            raise LLMError("DEEPSEEK_API_KEY 未设置；请复制 .env.example 为 .env 并填写，或使用 extractive 模式。")
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "stream": False,
        }
        try:
            with httpx.Client(timeout=timeout) as client:
                resp = client.post(
                    self.base_url + "/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                    json=payload,
                )
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]["content"]
            parsed = parse_json_object(msg)
            return {"json": parsed, "raw": msg, "usage": data.get("usage", {})}
        except LLMError:
            raise
        except Exception as exc:
            raise LLMError(f"DeepSeek 请求失败：{type(exc).__name__}: {exc}") from exc

