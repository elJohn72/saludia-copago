"""Tests del cliente LLM simple."""

import os
from unittest.mock import patch

from src.agent.llm_client import DEFAULT_GROQ_MODEL, SimpleLLM


def test_auto_selects_groq_when_api_key_present():
    with patch.dict(os.environ, {"GROQ_API_KEY": "test-key", "LLM_PROVIDER": ""}, clear=False):
        llm = SimpleLLM()
        assert llm.provider == "groq"
        assert llm.model == DEFAULT_GROQ_MODEL
        assert llm.is_available() is True


def test_explicit_none_disables_model():
    with patch.dict(os.environ, {"LLM_PROVIDER": "none", "GROQ_API_KEY": "test-key"}, clear=False):
        llm = SimpleLLM()
        assert llm.provider == "none"
        assert llm.is_available() is False


def test_complete_returns_none_without_provider():
    with patch.dict(os.environ, {"LLM_PROVIDER": "none"}, clear=False):
        llm = SimpleLLM()
        assert llm.complete("hola") is None
