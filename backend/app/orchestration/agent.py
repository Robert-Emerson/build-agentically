"""Single agent execution with streaming support."""

from datetime import datetime, UTC
from typing import AsyncIterator
from uuid import uuid4

from pydantic import BaseModel

from app.llm import BaseLLMProvider, LLMMessage, LLMStreamChunk
from app.prompts import AgentDefinition


class AgentExecutionRequest(BaseModel):
    """Request to execute an agent."""

    agent_id: str
    user_message: str
    context: dict | None = None
    conversation_history: list[dict] | None = None
    model_override: str | None = None
    temperature_override: float | None = None


class AgentExecutionResult(BaseModel):
    """Result of agent execution."""

    execution_id: str
    agent_id: str
    content: str
    model: str
    usage: dict
    started_at: datetime
    completed_at: datetime


class AgentRunner:
    """Runs a single agent with streaming support."""

    def __init__(
        self,
        agent_definition: AgentDefinition,
        llm_provider: BaseLLMProvider,
    ):
        self.agent = agent_definition
        self.llm = llm_provider

    def _build_messages(
        self,
        user_message: str,
        context: dict | None = None,
        conversation_history: list[dict] | None = None,
    ) -> list[LLMMessage]:
        """Build the message list for the LLM."""
        messages = []

        # System prompt (with optional context rendering)
        system_content = self.agent.system_prompt
        if context and "{{" in system_content:
            from app.prompts import get_prompt_loader
            loader = get_prompt_loader()
            system_content = loader.render_template(system_content, context)

        messages.append(LLMMessage(role="system", content=system_content))

        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history:
                messages.append(LLMMessage(role=msg["role"], content=msg["content"]))

        # Add current user message
        messages.append(LLMMessage(role="user", content=user_message))

        return messages

    async def execute(
        self,
        request: AgentExecutionRequest,
    ) -> AgentExecutionResult:
        """Execute the agent and return the complete result."""
        execution_id = str(uuid4())
        started_at = datetime.now(UTC)

        messages = self._build_messages(
            request.user_message,
            request.context,
            request.conversation_history,
        )

        model = request.model_override or self.agent.model_preference or "claude-sonnet-4-20250514"
        temperature = request.temperature_override or self.agent.temperature

        response = await self.llm.complete(
            messages=messages,
            model=model,
            temperature=temperature,
        )

        return AgentExecutionResult(
            execution_id=execution_id,
            agent_id=self.agent.id,
            content=response.content,
            model=model,
            usage=response.usage,
            started_at=started_at,
            completed_at=datetime.now(UTC),
        )

    async def stream(
        self,
        request: AgentExecutionRequest,
    ) -> AsyncIterator[LLMStreamChunk]:
        """Execute the agent with streaming output."""
        messages = self._build_messages(
            request.user_message,
            request.context,
            request.conversation_history,
        )

        model = request.model_override or self.agent.model_preference or "claude-sonnet-4-20250514"
        temperature = request.temperature_override or self.agent.temperature

        async for chunk in self.llm.stream(
            messages=messages,
            model=model,
            temperature=temperature,
        ):
            yield chunk
