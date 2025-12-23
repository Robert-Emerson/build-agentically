"""Unit tests for LLM base classes."""

import pytest
from app.llm.base import LLMMessage, LLMResponse, LLMStreamChunk, BaseLLMProvider


class TestLLMMessage:
    def test_create_user_message(self):
        msg = LLMMessage(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"

    def test_create_system_message(self):
        msg = LLMMessage(role="system", content="You are a helpful assistant")
        assert msg.role == "system"
        assert msg.content == "You are a helpful assistant"

    def test_create_assistant_message(self):
        msg = LLMMessage(role="assistant", content="Hi there!")
        assert msg.role == "assistant"
        assert msg.content == "Hi there!"


class TestLLMResponse:
    def test_create_response(self):
        response = LLMResponse(
            content="Hello, world!",
            model="test-model",
            usage={"input_tokens": 10, "output_tokens": 5},
            stop_reason="end_turn",
        )
        assert response.content == "Hello, world!"
        assert response.model == "test-model"
        assert response.usage["input_tokens"] == 10
        assert response.usage["output_tokens"] == 5
        assert response.stop_reason == "end_turn"

    def test_response_without_stop_reason(self):
        response = LLMResponse(
            content="Test",
            model="test-model",
            usage={"input_tokens": 1, "output_tokens": 1},
        )
        assert response.stop_reason is None


class TestLLMStreamChunk:
    def test_create_content_chunk(self):
        chunk = LLMStreamChunk(content="Hello")
        assert chunk.content == "Hello"
        assert chunk.is_final is False
        assert chunk.metadata is None

    def test_create_final_chunk(self):
        chunk = LLMStreamChunk(
            content="",
            is_final=True,
            metadata={"usage": {"input_tokens": 10, "output_tokens": 5}},
        )
        assert chunk.content == ""
        assert chunk.is_final is True
        assert chunk.metadata["usage"]["input_tokens"] == 10


class TestBaseLLMProvider:
    def test_is_abstract(self):
        """BaseLLMProvider should not be instantiable directly."""
        with pytest.raises(TypeError):
            BaseLLMProvider()

    @pytest.mark.asyncio
    async def test_default_token_counting(self):
        """Test the default token estimation method."""

        # Create a concrete implementation for testing
        class TestProvider(BaseLLMProvider):
            async def complete(self, messages, model, **kwargs):
                pass

            async def stream(self, messages, model, **kwargs):
                yield LLMStreamChunk(content="test")

        provider = TestProvider()
        # Default estimation is ~4 characters per token
        count = await provider.count_tokens("Hello, world!", "test-model")
        assert count == 3  # 13 chars / 4 = 3
