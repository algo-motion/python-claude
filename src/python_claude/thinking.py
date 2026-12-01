"""Chat with extended (adaptive) thinking enabled."""

# Standard library imports
from typing import Any

# Third-party imports
import anthropic
from anthropic.types import Message

# Project imports
from python_claude.config import DEFAULT_MODEL, get_client

# Constants
THINKING_MAX_TOKENS = 4000


# Functions
def chat_with_thinking(
    messages: list[dict[str, Any]],
    effort: str = "medium",
    client: anthropic.Anthropic | None = None,
    model: str = DEFAULT_MODEL,
) -> Message:
    """Send messages with adaptive thinking and a summarized thinking display."""
    client = client or get_client()
    return client.messages.create(
        model=model,
        max_tokens=THINKING_MAX_TOKENS,
        messages=messages,
        thinking={"type": "adaptive", "display": "summarized"},
        output_config={"effort": effort},
    )
