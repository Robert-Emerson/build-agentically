"""Unit tests for LLM factory."""

import pytest
from app.llm.factory import LLMFactory
from app.llm.base import BaseLLMProvider, LLMStreamChunk


class MockProvider(BaseLLMProvider):
    """Mock provider for testing."""

    async def complete(self, messages, model, **kwargs):
        pass

    async def stream(self, messages, model, **kwargs):
        yield LLMStreamChunk(content="test")


class TestLLMFactory:
    def setup_method(self):
        """Clear factory before each test."""
        LLMFactory.clear()

    def test_register_provider(self):
        provider = MockProvider()
        LLMFactory.register_provider("mock", provider)
        assert LLMFactory.has_provider("mock")

    def test_get_provider(self):
        provider = MockProvider()
        LLMFactory.register_provider("mock", provider)
        retrieved = LLMFactory.get_provider("mock")
        assert retrieved is provider

    def test_get_unregistered_provider_raises(self):
        with pytest.raises(ValueError, match="Provider 'unknown' not registered"):
            LLMFactory.get_provider("unknown")

    def test_list_providers(self):
        LLMFactory.register_provider("mock1", MockProvider())
        LLMFactory.register_provider("mock2", MockProvider())
        providers = LLMFactory.list_providers()
        assert "mock1" in providers
        assert "mock2" in providers

    def test_has_provider(self):
        assert not LLMFactory.has_provider("mock")
        LLMFactory.register_provider("mock", MockProvider())
        assert LLMFactory.has_provider("mock")

    def test_clear(self):
        LLMFactory.register_provider("mock", MockProvider())
        assert LLMFactory.has_provider("mock")
        LLMFactory.clear()
        assert not LLMFactory.has_provider("mock")

    def test_initialize_from_config_with_anthropic(self):
        LLMFactory.initialize_from_config({"anthropic_api_key": "test-key"})
        assert LLMFactory.has_provider("anthropic")

    def test_initialize_from_config_with_openai(self):
        LLMFactory.initialize_from_config({"openai_api_key": "test-key"})
        assert LLMFactory.has_provider("openai")

    def test_initialize_from_config_with_both(self):
        LLMFactory.initialize_from_config({
            "anthropic_api_key": "test-key",
            "openai_api_key": "test-key",
        })
        assert LLMFactory.has_provider("anthropic")
        assert LLMFactory.has_provider("openai")

    def test_initialize_from_config_empty(self):
        LLMFactory.initialize_from_config({})
        assert not LLMFactory.has_provider("anthropic")
        assert not LLMFactory.has_provider("openai")
