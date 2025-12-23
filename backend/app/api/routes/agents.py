"""Agent execution and streaming endpoints."""

import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from app.llm import LLMFactory
from app.prompts import get_prompt_loader, AgentDefinition
from app.orchestration import AgentRunner, AgentExecutionRequest, AgentExecutionResult

router = APIRouter()


class AgentInfo(BaseModel):
    """Public agent information."""

    id: str
    name: str
    description: str
    model_preference: str | None
    skills: list[str]


class ExecuteAgentRequest(BaseModel):
    """Request body for agent execution."""

    user_message: str
    context: dict | None = None
    conversation_history: list[dict] | None = None
    model_override: str | None = None
    temperature_override: float | None = None


def get_agent_runner(agent_id: str) -> AgentRunner:
    """Get an agent runner for the specified agent."""
    loader = get_prompt_loader()

    try:
        agent_def = loader.load_agent(agent_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    # Get an LLM provider (prefer anthropic, fall back to openai)
    if LLMFactory.has_provider("anthropic"):
        provider = LLMFactory.get_provider("anthropic")
    elif LLMFactory.has_provider("openai"):
        provider = LLMFactory.get_provider("openai")
    else:
        raise HTTPException(
            status_code=503,
            detail="No LLM provider configured. Set ANTHROPIC_API_KEY or OPENAI_API_KEY.",
        )

    return AgentRunner(agent_def, provider)


@router.get("", response_model=list[AgentInfo])
async def list_agents():
    """List all available agents."""
    loader = get_prompt_loader()
    agent_ids = loader.list_agents()

    agents = []
    for agent_id in agent_ids:
        try:
            agent_def = loader.load_agent(agent_id)
            agents.append(
                AgentInfo(
                    id=agent_def.id,
                    name=agent_def.name,
                    description=agent_def.description,
                    model_preference=agent_def.model_preference,
                    skills=agent_def.skills,
                )
            )
        except Exception:
            # Skip malformed agent files
            continue

    return agents


@router.get("/{agent_id}", response_model=AgentInfo)
async def get_agent(agent_id: str):
    """Get information about a specific agent."""
    loader = get_prompt_loader()

    try:
        agent_def = loader.load_agent(agent_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    return AgentInfo(
        id=agent_def.id,
        name=agent_def.name,
        description=agent_def.description,
        model_preference=agent_def.model_preference,
        skills=agent_def.skills,
    )


@router.post("/{agent_id}/execute", response_model=AgentExecutionResult)
async def execute_agent(agent_id: str, request: ExecuteAgentRequest):
    """Execute an agent and return the complete response."""
    runner = get_agent_runner(agent_id)

    exec_request = AgentExecutionRequest(
        agent_id=agent_id,
        user_message=request.user_message,
        context=request.context,
        conversation_history=request.conversation_history,
        model_override=request.model_override,
        temperature_override=request.temperature_override,
    )

    try:
        result = await runner.execute(exec_request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{agent_id}/stream")
async def stream_agent(agent_id: str, request: ExecuteAgentRequest):
    """Execute an agent with SSE streaming response."""
    runner = get_agent_runner(agent_id)

    exec_request = AgentExecutionRequest(
        agent_id=agent_id,
        user_message=request.user_message,
        context=request.context,
        conversation_history=request.conversation_history,
        model_override=request.model_override,
        temperature_override=request.temperature_override,
    )

    async def event_generator():
        try:
            async for chunk in runner.stream(exec_request):
                if chunk.content:
                    yield {
                        "event": "token",
                        "data": json.dumps({"content": chunk.content}),
                    }
                if chunk.is_final:
                    yield {
                        "event": "done",
                        "data": json.dumps({"metadata": chunk.metadata}),
                    }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)}),
            }

    return EventSourceResponse(event_generator())
