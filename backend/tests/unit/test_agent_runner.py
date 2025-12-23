"""Unit tests for agent runner."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.prompts.loader import AgentDefinition
from app.orchestration.agent import AgentRunner, AgentExecutionRequest
from app.llm.base import LLMResponse, LLMStreamChunk, BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    """Mock LLM provider for testing."""

    def __init__(self):
        self.complete_response = LLMResponse(
            content="Test response",
            model="test-model",
            usage={"input_tokens": 10, "output_tokens": 5},
            stop_reason="end_turn",
        )
        self.stream_chunks = [
            LLMStreamChunk(content="Hello", is_final=False),
            LLMStreamChunk(content=" world", is_final=False),
            LLMStreamChunk(content="", is_final=True, metadata={"usage": {"input_tokens": 10, "output_tokens": 5}}),
        ]

    async def complete(self, messages, model, **kwargs):
        return self.complete_response

    async def stream(self, messages, model, **kwargs):
        for chunk in self.stream_chunks:
            yield chunk


@pytest.fixture
def agent_definition():
    return AgentDefinition(
        id="test_agent",
        name="Test Agent",
        description="A test agent",
        system_prompt="You are a helpful assistant.",
        model_preference="test-model",
        temperature=0.5,
    )


@pytest.fixture
def mock_provider():
    return MockLLMProvider()


@pytest.fixture
def agent_runner(agent_definition, mock_provider):
    return AgentRunner(agent_definition, mock_provider)


class TestAgentRunner:
    def test_build_messages_basic(self, agent_runner):
        messages = agent_runner._build_messages("Hello")

        assert len(messages) == 2
        assert messages[0].role == "system"
        assert messages[0].content == "You are a helpful assistant."
        assert messages[1].role == "user"
        assert messages[1].content == "Hello"

    def test_build_messages_with_history(self, agent_runner):
        history = [
            {"role": "user", "content": "Previous question"},
            {"role": "assistant", "content": "Previous answer"},
        ]
        messages = agent_runner._build_messages("New question", conversation_history=history)

        assert len(messages) == 4
        assert messages[0].role == "system"
        assert messages[1].role == "user"
        assert messages[1].content == "Previous question"
        assert messages[2].role == "assistant"
        assert messages[2].content == "Previous answer"
        assert messages[3].role == "user"
        assert messages[3].content == "New question"

    @pytest.mark.asyncio
    async def test_execute(self, agent_runner):
        request = AgentExecutionRequest(
            agent_id="test_agent",
            user_message="Hello",
        )

        result = await agent_runner.execute(request)

        assert result.agent_id == "test_agent"
        assert result.content == "Test response"
        assert result.model == "test-model"
        assert result.usage["input_tokens"] == 10
        assert result.usage["output_tokens"] == 5
        assert result.execution_id is not None
        assert result.started_at is not None
        assert result.completed_at is not None

    @pytest.mark.asyncio
    async def test_execute_with_model_override(self, agent_definition, mock_provider):
        runner = AgentRunner(agent_definition, mock_provider)
        request = AgentExecutionRequest(
            agent_id="test_agent",
            user_message="Hello",
            model_override="custom-model",
        )

        result = await runner.execute(request)
        # Note: The mock doesn't actually use the model, but the result should reflect it
        assert result.model == "custom-model"

    @pytest.mark.asyncio
    async def test_stream(self, agent_runner):
        request = AgentExecutionRequest(
            agent_id="test_agent",
            user_message="Hello",
        )

        chunks = []
        async for chunk in agent_runner.stream(request):
            chunks.append(chunk)

        assert len(chunks) == 3
        assert chunks[0].content == "Hello"
        assert chunks[1].content == " world"
        assert chunks[2].is_final is True

    @pytest.mark.asyncio
    async def test_stream_concatenated_content(self, agent_runner):
        request = AgentExecutionRequest(
            agent_id="test_agent",
            user_message="Hello",
        )

        full_content = ""
        async for chunk in agent_runner.stream(request):
            full_content += chunk.content

        assert full_content == "Hello world"


class TestAgentExecutionRequest:
    def test_minimal_request(self):
        request = AgentExecutionRequest(
            agent_id="test",
            user_message="Hello",
        )
        assert request.agent_id == "test"
        assert request.user_message == "Hello"
        assert request.context is None
        assert request.conversation_history is None
        assert request.model_override is None
        assert request.temperature_override is None

    def test_full_request(self):
        request = AgentExecutionRequest(
            agent_id="test",
            user_message="Hello",
            context={"key": "value"},
            conversation_history=[{"role": "user", "content": "Hi"}],
            model_override="custom-model",
            temperature_override=0.9,
        )
        assert request.context == {"key": "value"}
        assert len(request.conversation_history) == 1
        assert request.model_override == "custom-model"
        assert request.temperature_override == 0.9
