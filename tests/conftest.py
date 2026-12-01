"""Shared fixtures and fake Anthropic objects for the test suite."""

# Standard library imports
from types import SimpleNamespace
from unittest.mock import MagicMock

# Third-party imports
import pytest


# Functions
def text_block(text: str, citations: list | None = None) -> SimpleNamespace:
    """Build a fake text content block."""
    return SimpleNamespace(type="text", text=text, citations=citations)


def tool_use_block(name: str, tool_input: dict, block_id: str = "toolu_1") -> SimpleNamespace:
    """Build a fake tool_use content block."""
    return SimpleNamespace(type="tool_use", name=name, input=tool_input, id=block_id)


def fake_message(*blocks: SimpleNamespace, stop_reason: str = "end_turn") -> SimpleNamespace:
    """Build a fake response message."""
    return SimpleNamespace(content=list(blocks), stop_reason=stop_reason)


# Fixtures
@pytest.fixture(autouse=True)
def dummy_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make sure no test can accidentally use a real API key."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")


@pytest.fixture
def fake_client() -> MagicMock:
    """A fake Anthropic client that returns a simple text answer by default."""
    client = MagicMock()
    client.messages.create.return_value = fake_message(text_block("Hello"))
    return client
