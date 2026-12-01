"""Multi-turn chat session built on the Anthropic Messages API."""

# Standard library imports
from typing import Any

# Third-party imports
import anthropic
from anthropic.types import Message

# Project imports
from python_claude.config import DEFAULT_MAX_TOKENS, DEFAULT_MODEL, get_client
from python_claude.messages import extract_text

# Constants
USER_ROLE = "user"
ASSISTANT_ROLE = "assistant"


# Classes
class ChatSession:
    """Keep the conversation history and send it to Claude."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        system: str | None = None,
        client: anthropic.Anthropic | None = None,
    ) -> None:
        self.messages: list[dict[str, Any]] = []
        self.model = model
        self.max_tokens = max_tokens
        self.system = system or None
        self.client = client or get_client()

    def add_message(self, role: str, content: Any) -> None:
        """Append a message to the history.

        Args:
            role: ``"user"`` or ``"assistant"``.
            content: A string or a list of content blocks.
        """
        self.messages.append({"role": role, "content": content})

    def set_system_prompt(self, text: str | None) -> None:
        """Set the system prompt; ``None`` or an empty string clears it."""
        self.system = text or None

    def _build_params(self, tools: list[Any] | None = None) -> dict[str, Any]:
        """Build fresh request parameters so nothing leaks between calls."""
        params: dict[str, Any] = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": self.messages,
        }
        if self.system:
            params["system"] = self.system
        if tools:
            params["tools"] = tools
        return params

    def chat(self, tools: list[Any] | None = None) -> Message:
        """Send the history and return the raw response message."""
        return self.client.messages.create(**self._build_params(tools))

    def chat_text(self, tools: list[Any] | None = None) -> str:
        """Send the history and return only the response text."""
        return extract_text(self.chat(tools))

    def stream(self) -> str:
        """Stream the response to stdout and return the full text."""
        print("\n-------------AI is answering-------------\n")
        final_text = ""
        with self.client.messages.stream(**self._build_params()) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
                final_text += text
        print("\n\n-----------------AI finished answering-----------------\n")
        return final_text
