import threading
from unittest.mock import MagicMock, patch

import pytest

from llm_compare.config import Settings
from llm_compare.ui.app import LLMCompareApp, PROVIDERS


@pytest.fixture(scope="module")
def app():
    """Create a single app instance for all UI tests (Tk can't reinitialize)."""
    settings = Settings(
        claude_api_key="fake-claude",
        openai_api_key="fake-openai",
        gemini_api_key="fake-gemini",
    )
    with patch("llm_compare.ui.app.ClaudeClient"), \
         patch("llm_compare.ui.app.GPTClient"), \
         patch("llm_compare.ui.app.GeminiClient"):
        application = LLMCompareApp(settings)
    yield application
    application.destroy()


class TestUIComponents:
    def test_all_provider_buttons_exist(self, app):
        for provider in PROVIDERS:
            assert provider in app.buttons
            assert app.buttons[provider].cget("text") == provider.capitalize()

    def test_compare_all_button_exists(self, app):
        assert "compare_all" in app.buttons
        assert app.buttons["compare_all"].cget("text") == "Compare All"

    def test_clear_button_exists(self, app):
        assert "clear" in app.buttons
        assert app.buttons["clear"].cget("text") == "Clear All"

    def test_response_boxes_exist(self, app):
        for provider in PROVIDERS:
            assert provider in app.response_boxes

    def test_query_input_exists(self, app):
        assert app.query_input is not None


class TestUIActions:
    @pytest.fixture(autouse=True)
    def _reset(self, app):
        """Clear UI state before each test."""
        app._on_clear()
        app._set_buttons_state("normal")

    def test_clear_all_empties_everything(self, app):
        app.query_input.insert("1.0", "test query")
        for provider in PROVIDERS:
            app.response_boxes[provider].insert("1.0", "some response")

        app._on_clear()

        assert app.query_input.get("1.0", "end").strip() == ""
        for provider in PROVIDERS:
            assert app.response_boxes[provider].get("1.0", "end").strip() == ""

    def test_single_click_empty_query_shows_warning(self, app):
        app._on_single("claude")
        text = app.response_boxes["claude"].get("1.0", "end").strip()
        assert "Please enter a query" in text

    def test_compare_all_empty_query_shows_warning(self, app):
        app._on_compare_all()
        for provider in PROVIDERS:
            text = app.response_boxes[provider].get("1.0", "end").strip()
            assert "Please enter a query" in text

    def test_single_click_with_query_calls_llm(self, app):
        app.query_input.insert("1.0", "What is Python?")

        # Mock the client's generate to return immediately
        mock_client = MagicMock()
        mock_client.generate.return_value = "Python is a language"
        app._clients["claude"] = mock_client

        # Bypass threading to test synchronously
        with patch("llm_compare.ui.app.threading.Thread") as mock_thread:
            mock_thread.return_value.start = MagicMock()
            app._on_single("claude")
            mock_thread.assert_called_once()
            # Verify thread target and args
            call_args = mock_thread.call_args
            assert call_args.kwargs["target"] == app._call_llm
            assert call_args.kwargs["args"] == ("claude", "What is Python?")

    def test_set_response_updates_textbox(self, app):
        app._set_response("gpt", "Hello from GPT")
        text = app.response_boxes["gpt"].get("1.0", "end").strip()
        assert text == "Hello from GPT"

    def test_set_response_replaces_previous(self, app):
        app._set_response("gemini", "First response")
        app._set_response("gemini", "Second response")
        text = app.response_boxes["gemini"].get("1.0", "end").strip()
        assert text == "Second response"

    def test_buttons_disabled_during_loading(self, app):
        app._set_buttons_state("disabled")
        for btn in app.buttons.values():
            assert btn.cget("state") == "disabled"

    def test_buttons_reenabled(self, app):
        app._set_buttons_state("disabled")
        app._set_buttons_state("normal")
        for btn in app.buttons.values():
            assert btn.cget("state") == "normal"
