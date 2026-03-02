import os
from unittest.mock import patch

from llm_compare.config import Settings


class TestSettings:
    def test_load_from_env_vars(self):
        env = {
            "ANTHROPIC_API_KEY": "sk-ant-test",
            "OPENAI_API_KEY": "sk-openai-test",
            "GEMINI_API_KEY": "gemini-test",
        }
        with patch.dict(os.environ, env, clear=False):
            s = Settings.load()
        assert s.claude_api_key == "sk-ant-test"
        assert s.openai_api_key == "sk-openai-test"
        assert s.gemini_api_key == "gemini-test"

    def test_default_models(self):
        s = Settings()
        assert s.claude_model == "claude-sonnet-4-20250514"
        assert s.openai_model == "gpt-4o"
        assert s.gemini_model == "gemini-2.0-flash"

    def test_custom_models_from_env(self):
        env = {
            "CLAUDE_MODEL": "claude-haiku-4-5-20251001",
            "OPENAI_MODEL": "gpt-4o-mini",
            "GEMINI_MODEL": "gemini-1.5-pro",
        }
        with patch.dict(os.environ, env, clear=False):
            s = Settings.load()
        assert s.claude_model == "claude-haiku-4-5-20251001"
        assert s.openai_model == "gpt-4o-mini"
        assert s.gemini_model == "gemini-1.5-pro"

    def test_missing_keys_returns_empty_string(self):
        with patch("llm_compare.config.settings.load_dotenv"), \
             patch.dict(os.environ, {}, clear=True):
            s = Settings.load()
        assert s.claude_api_key == ""
        assert s.openai_api_key == ""
        assert s.gemini_api_key == ""

    def test_validate_key_present(self):
        s = Settings(claude_api_key="sk-test")
        assert s.validate_key("claude") == "sk-test"

    def test_validate_key_missing(self):
        s = Settings()
        assert s.validate_key("claude") is None

    def test_validate_key_unknown_provider(self):
        s = Settings()
        assert s.validate_key("unknown") is None
