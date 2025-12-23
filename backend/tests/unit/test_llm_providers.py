"""Unit tests for LLM providers with mocked API clients."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.llm.base import LLMMessage
from app.llm.providers.anthropic_provider import AnthropicProvider
from app.llm.providers.openai_provider import OpenAICompatibleProvider


class TestAnthropicProvider:
    @pytest.fixture
    def provider(self):
        with patch("app.llm.providers.anthropic_provider.AsyncAnthropic") as mock_client:
            provider = AnthropicProvider(api_key="test-key")
            provider.client = mock_client.return_value
            yield provider

    @pytest.mark.asyncio
    async def test_complete_extracts_system_message(self, provider):
        """System messages should be passed separately to Anthropic."""
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Hello!")]
        mock_response.usage.input_tokens = 10
        mock_response.usage.output_tokens = 5
        mock_response.stop_reason = "end_turn"

        provider.client.messages.create = AsyncMock(return_value=mock_response)

        messages = [
            LLMMessage(role="system", content="You are helpful"),
            LLMMessage(role="user", content="Hi"),
        ]

        response = await provider.complete(messages, model="claude-3-sonnet-20240229")

        # Verify system message was extracted
        call_args = provider.client.messages.create.call_args
        assert call_args.kwargs["system"] == "You are helpful"
        assert call_args.kwargs["messages"] == [{"role": "user", "content": "Hi"}]

        # Verify response
        assert response.content == "Hello!"
        assert response.usage["input_tokens"] == 10
        assert response.usage["output_tokens"] == 5

    @pytest.mark.asyncio
    async def test_complete_without_system_message(self, provider):
        """Should work without a system message."""
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Hello!")]
        mock_response.usage.input_tokens = 5
        mock_response.usage.output_tokens = 3
        mock_response.stop_reason = "end_turn"

        provider.client.messages.create = AsyncMock(return_value=mock_response)

        messages = [LLMMessage(role="user", content="Hi")]
        response = await provider.complete(messages, model="claude-3-sonnet-20240229")

        call_args = provider.client.messages.create.call_args
        assert call_args.kwargs["system"] == ""
        assert response.content == "Hello!"


class TestOpenAICompatibleProvider:
    @pytest.fixture
    def provider(self):
        with patch("app.llm.providers.openai_provider.AsyncOpenAI") as mock_client:
            provider = OpenAICompatibleProvider(api_key="test-key")
            provider.client = mock_client.return_value
            yield provider

    @pytest.mark.asyncio
    async def test_complete_formats_messages(self, provider):
        """Messages should be formatted correctly for OpenAI."""
        mock_choice = MagicMock()
        mock_choice.message.content = "Hello!"
        mock_choice.finish_reason = "stop"

        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        mock_response.usage.prompt_tokens = 10
        mock_response.usage.completion_tokens = 5

        provider.client.chat.completions.create = AsyncMock(return_value=mock_response)

        messages = [
            LLMMessage(role="system", content="You are helpful"),
            LLMMessage(role="user", content="Hi"),
        ]

        response = await provider.complete(messages, model="gpt-4")

        # Verify messages were formatted correctly
        call_args = provider.client.chat.completions.create.call_args
        expected_messages = [
            {"role": "system", "content": "You are helpful"},
            {"role": "user", "content": "Hi"},
        ]
        assert call_args.kwargs["messages"] == expected_messages

        # Verify response
        assert response.content == "Hello!"
        assert response.usage["input_tokens"] == 10
        assert response.usage["output_tokens"] == 5
        assert response.stop_reason == "stop"

    @pytest.mark.asyncio
    async def test_complete_with_custom_base_url(self):
        """Should support custom base URL for compatible APIs."""
        with patch("app.llm.providers.openai_provider.AsyncOpenAI") as mock_client:
            provider = OpenAICompatibleProvider(
                api_key="test-key",
                base_url="http://localhost:11434/v1"
            )
            # Verify base_url was passed to client
            mock_client.assert_called_with(
                api_key="test-key",
                base_url="http://localhost:11434/v1"
            )

    @pytest.mark.asyncio
    async def test_complete_handles_none_content(self, provider):
        """Should handle None content gracefully."""
        mock_choice = MagicMock()
        mock_choice.message.content = None
        mock_choice.finish_reason = "stop"

        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        mock_response.usage.prompt_tokens = 5
        mock_response.usage.completion_tokens = 0

        provider.client.chat.completions.create = AsyncMock(return_value=mock_response)

        messages = [LLMMessage(role="user", content="Hi")]
        response = await provider.complete(messages, model="gpt-4")

        assert response.content == ""
