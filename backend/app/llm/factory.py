from app.llm.base import BaseLLMProvider
from app.llm.providers.anthropic_provider import AnthropicProvider
from app.llm.providers.openai_provider import OpenAICompatibleProvider


class LLMFactory:
    """Factory for creating and managing LLM providers."""

    _providers: dict[str, BaseLLMProvider] = {}

    @classmethod
    def register_provider(cls, name: str, provider: BaseLLMProvider) -> None:
        """Register a provider instance."""
        cls._providers[name] = provider

    @classmethod
    def get_provider(cls, name: str) -> BaseLLMProvider:
        """Get a registered provider by name."""
        if name not in cls._providers:
            raise ValueError(f"Provider '{name}' not registered")
        return cls._providers[name]

    @classmethod
    def list_providers(cls) -> list[str]:
        """List all registered provider names."""
        return list(cls._providers.keys())

    @classmethod
    def has_provider(cls, name: str) -> bool:
        """Check if a provider is registered."""
        return name in cls._providers

    @classmethod
    def initialize_from_config(cls, config: dict) -> None:
        """Initialize providers from configuration dictionary.

        Args:
            config: Dictionary with optional keys:
                - anthropic_api_key: API key for Anthropic
                - openai_api_key: API key for OpenAI
                - openai_base_url: Optional base URL for OpenAI-compatible APIs
        """
        if config.get("anthropic_api_key"):
            cls.register_provider(
                "anthropic",
                AnthropicProvider(api_key=config["anthropic_api_key"]),
            )

        if config.get("openai_api_key"):
            cls.register_provider(
                "openai",
                OpenAICompatibleProvider(
                    api_key=config["openai_api_key"],
                    base_url=config.get("openai_base_url"),
                ),
            )

    @classmethod
    def clear(cls) -> None:
        """Clear all registered providers."""
        cls._providers.clear()
