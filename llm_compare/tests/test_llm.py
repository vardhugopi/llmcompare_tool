from unittest.mock import MagicMock, patch

from llm_compare.llm import ClaudeClient, GPTClient, GeminiClient


class TestClaudeClient:
    @patch("llm_compare.llm.claude_client.anthropic.Anthropic")
    def test_generate_returns_text(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client

        mock_block = MagicMock()
        mock_block.text = "Hello from Claude"
        mock_response = MagicMock()
        mock_response.content = [mock_block]
        mock_client.messages.create.return_value = mock_response

        client = ClaudeClient(api_key="sk-test")
        result = client.generate("Hi")

        assert result == "Hello from Claude"
        mock_client.messages.create.assert_called_once_with(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": "Hi"}],
        )

    @patch("llm_compare.llm.claude_client.anthropic.Anthropic")
    def test_generate_propagates_error(self, mock_anthropic_cls):
        mock_client = MagicMock()
        mock_anthropic_cls.return_value = mock_client
        mock_client.messages.create.side_effect = RuntimeError("API down")

        client = ClaudeClient(api_key="sk-test")
        try:
            client.generate("Hi")
            assert False, "Should have raised"
        except RuntimeError as e:
            assert "API down" in str(e)


class TestGPTClient:
    @patch("llm_compare.llm.gpt_client.openai.OpenAI")
    def test_generate_returns_text(self, mock_openai_cls):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_message = MagicMock()
        mock_message.content = "Hello from GPT"
        mock_choice = MagicMock()
        mock_choice.message = mock_message
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response

        client = GPTClient(api_key="sk-test")
        result = client.generate("Hi")

        assert result == "Hello from GPT"
        mock_client.chat.completions.create.assert_called_once_with(
            model="gpt-4o",
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=1024,
        )

    @patch("llm_compare.llm.gpt_client.openai.OpenAI")
    def test_generate_propagates_error(self, mock_openai_cls):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_client.chat.completions.create.side_effect = RuntimeError("Rate limited")

        client = GPTClient(api_key="sk-test")
        try:
            client.generate("Hi")
            assert False, "Should have raised"
        except RuntimeError as e:
            assert "Rate limited" in str(e)


class TestGeminiClient:
    @patch("llm_compare.llm.gemini_client.genai")
    def test_generate_returns_text(self, mock_genai):
        mock_client = MagicMock()
        mock_genai.Client.return_value = mock_client

        mock_response = MagicMock()
        mock_response.text = "Hello from Gemini"
        mock_client.models.generate_content.return_value = mock_response

        client = GeminiClient(api_key="gemini-test")
        result = client.generate("Hi")

        assert result == "Hello from Gemini"
        mock_client.models.generate_content.assert_called_once_with(
            model="gemini-2.0-flash",
            contents="Hi",
        )

    @patch("llm_compare.llm.gemini_client.genai")
    def test_generate_propagates_error(self, mock_genai):
        mock_client = MagicMock()
        mock_genai.Client.return_value = mock_client
        mock_client.models.generate_content.side_effect = RuntimeError("Quota exceeded")

        client = GeminiClient(api_key="gemini-test")
        try:
            client.generate("Hi")
            assert False, "Should have raised"
        except RuntimeError as e:
            assert "Quota exceeded" in str(e)
