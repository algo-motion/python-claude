"""Helpers for working with Anthropic message objects."""

# Standard library imports
from typing import Any


# Functions
def extract_text(message: Any) -> str:
    """Join the text of all text blocks in a message.

    Args:
        message: A message (or any object) with a ``content`` list of blocks.

    Returns:
        The concatenated text, or an empty string if there are no text blocks.
    """
    return "".join(block.text for block in message.content if block.type == "text")
