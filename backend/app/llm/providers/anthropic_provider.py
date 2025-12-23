from typing import AsyncIterator

from anthropic import AsyncAnthropic

from app.llm.base import BaseLLMProvider, LLMMessage, LLMResponse, LLMStreamChunk


class AnthropicProvider(BaseLLMProvider):
    """LLM provider for Anthropic's Claude models."""

    def __init__(self, api_key: str):
        self.client = AsyncAnthropic(api_key=api_key)

    async def complete(
        self,
        messages: list[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> LLMResponse:
        # Extract system message (Anthropic handles it separately)
        system_msg = None
        chat_messages = []
        for msg in messages:
            if msg.role == "system":
                system_msg = msg.content
            else:
                chat_messages.append({"role": msg.role, "content": msg.content})

        response = await self.client.messages.create(
            model=model,
            system=system_msg or "",
            messages=chat_messages,
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs,
        )

        return LLMResponse(
            content=response.content[0].text,
            model=model,
            usage={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            },
            stop_reason=response.stop_reason,
        )

    async def stream(
        self,
        messages: list[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AsyncIterator[LLMStreamChunk]:
        # Extract system message
        system_msg = None
        chat_messages = []
        for msg in messages:
            if msg.role == "system":
                system_msg = msg.content
            else:
                chat_messages.append({"role": msg.role, "content": msg.content})

        async with self.client.messages.stream(
            model=model,
            system=system_msg or "",
            messages=chat_messages,
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs,
        ) as stream:
            async for text in stream.text_stream:
                yield LLMStreamChunk(content=text, is_final=False)

            # Get final message for metadata
            final_message = await stream.get_final_message()
            yield LLMStreamChunk(
                content="",
                is_final=True,
                metadata={
                    "usage": {
                        "input_tokens": final_message.usage.input_tokens,
                        "output_tokens": final_message.usage.output_tokens,
                    },
                    "stop_reason": final_message.stop_reason,
                },
            )

    async def count_tokens(self, text: str, model: str) -> int:
        # Use Anthropic's token counting
        result = await self.client.count_tokens(text)
        return result
