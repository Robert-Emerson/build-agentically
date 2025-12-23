"""Pytest configuration and fixtures."""

import pytest


@pytest.fixture(autouse=True)
def reset_llm_factory():
    """Reset LLM factory before each test."""
    from app.llm.factory import LLMFactory
    LLMFactory.clear()
    yield
    LLMFactory.clear()
