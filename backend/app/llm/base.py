from abc import ABC, abstractmethod
from typing import AsyncIterator

from pydantic import BaseModel


class LLMMessage(BaseModel):
    role: str  # "user", "assistant", "system"
    content: str


class LLMResponse(BaseModel):
    content: str
    model: str
    usage: dict  # {"input_tokens": int, "output_tokens": int}
    stop_reason: str | None = None


class LLMStreamChunk(BaseModel):
    content: str
    is_final: bool = False
    metadata: dict | None = None


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def complete(
        self,
        messages: list[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> LLMResponse:
        """Generate a completion for the given messages."""
        pass

    @abstractmethod
    async def stream(
        self,
        messages: list[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AsyncIterator[LLMStreamChunk]:
        """Stream a completion for the given messages."""
        pass

    async def count_tokens(self, text: str, model: str) -> int:
        """Estimate token count. Override for provider-specific counting."""
        # Simple estimation: ~4 characters per token
        return len(text) // 4
