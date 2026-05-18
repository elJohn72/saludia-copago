"""Cliente LLM simple para pruebas: Groq (nube) u Ollama (local)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Literal

Provider = Literal["groq", "ollama", "none"]

DEFAULT_GROQ_MODEL = "llama-3.1-8b-instant"
DEFAULT_OLLAMA_MODEL = "llama3.2:1b"


class SimpleLLM:
    def __init__(self) -> None:
        self.groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
        self.ollama_base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        self.provider = self._resolve_provider()
        self.model = self._resolve_model()
        self._groq_client = None

    def _resolve_provider(self) -> Provider:
        explicit = os.getenv("LLM_PROVIDER", "").strip().lower()
        if explicit in ("groq", "ollama", "none"):
            return explicit  # type: ignore[return-value]
        if self.groq_api_key:
            return "groq"
        if self._ollama_available():
            return "ollama"
        return "none"

    def _resolve_model(self) -> str:
        configured = os.getenv("LLM_MODEL", "").strip()
        if configured:
            return configured
        if self.provider == "ollama":
            return DEFAULT_OLLAMA_MODEL
        if self.provider == "groq":
            return DEFAULT_GROQ_MODEL
        return ""

    def _ollama_available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.ollama_base}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=2) as resp:
                return resp.status == 200
        except (urllib.error.URLError, TimeoutError, OSError):
            return False

    def is_available(self) -> bool:
        if self.provider == "groq":
            return bool(self.groq_api_key)
        if self.provider == "ollama":
            return self._ollama_available()
        return False

    def describe_mode(self) -> str:
        if not self.is_available():
            return "Análisis clínico automatizado"
        return "Asistente inteligente activo"

    def _get_groq_client(self):
        if self._groq_client is None and self.groq_api_key:
            try:
                from groq import Groq

                self._groq_client = Groq(api_key=self.groq_api_key)
            except Exception:
                self._groq_client = False
        return self._groq_client if self._groq_client is not False else None

    def complete(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 200,
    ) -> str | None:
        if not self.is_available():
            return None
        if self.provider == "ollama":
            return self._complete_ollama(prompt, temperature, max_tokens)
        return self._complete_groq(prompt, temperature, max_tokens)

    def _complete_groq(self, prompt: str, temperature: float, max_tokens: int) -> str | None:
        client = self._get_groq_client()
        if not client:
            return None
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            text = response.choices[0].message.content or ""
            return text.strip() or None
        except Exception:
            return None

    def _complete_ollama(self, prompt: str, temperature: float, max_tokens: int) -> str | None:
        payload = json.dumps(
            {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self.ollama_base}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text = (data.get("response") or "").strip()
                return text or None
        except Exception:
            return None


_llm: SimpleLLM | None = None


def get_llm() -> SimpleLLM:
    global _llm
    if _llm is None:
        _llm = SimpleLLM()
    return _llm
