"""Client-side implementation of Claude's text editor tool and its agent loop."""

# Standard library imports
from pathlib import Path
from typing import Any

# Third-party imports
import anthropic
from anthropic.types import Message, ToolResultBlockParam

# Project imports
from python_claude.config import DEFAULT_MAX_TOKENS, DEFAULT_MODEL, get_client
from python_claude.messages import extract_text

# Constants
TEXT_EDITOR_TOOL = {
    "type": "text_editor_20250728",
    "name": "str_replace_based_edit_tool",
    "max_characters": 10000,
}


# Classes
class TextEditor:
    """Execute text editor commands, restricted to files inside ``base_dir``."""

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = Path(base_dir).resolve()

    def _resolve_path(self, path: str) -> Path:
        """Resolve a relative path and reject anything outside ``base_dir``."""
        full_path = (self.base_dir / path).resolve()
        if not full_path.is_relative_to(self.base_dir):
            raise ValueError(f"Path is outside the project: {path}")
        return full_path

    def handle(self, tool_input: dict[str, Any]) -> str:
        """Run one command (``view``, ``str_replace``, ``create`` or ``insert``).

        Args:
            tool_input: The ``input`` of a tool_use block.

        Returns:
            The text result to send back to Claude.

        Raises:
            ValueError: For an unknown command, a bad path or a failed replacement.
        """
        command = tool_input["command"]
        path = self._resolve_path(tool_input["path"])
        match command:
            case "view":
                return self._view(path, tool_input.get("view_range"))
            case "str_replace":
                return self._str_replace(path, tool_input["old_str"], tool_input.get("new_str", ""))
            case "create":
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(tool_input["file_text"], encoding="utf-8")
                return f"File created: {tool_input['path']}"
            case "insert":
                return self._insert(path, tool_input["insert_line"], tool_input["insert_text"])
            case _:
                raise ValueError(f"Unknown command: {command}")

    @staticmethod
    def _view(path: Path, view_range: list[int] | None) -> str:
        """Return a directory listing or the file content with line numbers."""
        if path.is_dir():
            return "\n".join(sorted(item.name for item in path.iterdir()))
        lines = path.read_text(encoding="utf-8").splitlines()
        start = 1
        if view_range:
            start, end = view_range
            if end == -1:
                end = len(lines)
            lines = lines[start - 1 : end]
        return "\n".join(f"{number}: {line}" for number, line in enumerate(lines, start))

    @staticmethod
    def _str_replace(path: Path, old_str: str, new_str: str) -> str:
        """Replace ``old_str``, which must appear exactly once in the file."""
        content = path.read_text(encoding="utf-8")
        count = content.count(old_str)
        if count == 0:
            raise ValueError("No match found for replacement text")
        if count > 1:
            raise ValueError(f"Found {count} matches, old_str must be unique")
        path.write_text(content.replace(old_str, new_str), encoding="utf-8")
        return "Successfully replaced text"

    @staticmethod
    def _insert(path: Path, insert_line: int, insert_text: str) -> str:
        """Insert text after ``insert_line`` (0 means the top of the file)."""
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[insert_line:insert_line] = insert_text.splitlines()
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return f"Inserted text after line {insert_line}"


# Functions
def _run_editor_tools(message: Message, editor: TextEditor) -> list[ToolResultBlockParam]:
    """Execute all tool_use blocks; errors become ``is_error=True`` results."""
    results = []
    for block in message.content:
        if block.type != "tool_use":
            continue
        try:
            content = editor.handle(block.input)
            is_error = False
        except Exception as error:
            content = f"Error: {error}"
            is_error = True
        results.append(
            ToolResultBlockParam(
                type="tool_result", tool_use_id=block.id, content=content, is_error=is_error
            )
        )
    return results


def run_editor_agent(
    question: str,
    messages: list[dict[str, Any]],
    editor: TextEditor,
    client: anthropic.Anthropic | None = None,
    model: str = DEFAULT_MODEL,
) -> str:
    """Ask Claude a question and let it use the text editor until it finishes.

    Args:
        question: The user's question.
        messages: Conversation history; updated in place.
        editor: The editor that executes tool calls.
        client: Optional Anthropic client (defaults to the shared one).
        model: Model name.

    Returns:
        The final answer text.
    """
    client = client or get_client()

    def _create() -> Message:
        return client.messages.create(
            model=model,
            max_tokens=DEFAULT_MAX_TOKENS,
            messages=messages,
            tools=[TEXT_EDITOR_TOOL],
        )

    messages.append({"role": "user", "content": question})
    response = _create()
    while response.stop_reason == "tool_use":
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": _run_editor_tools(response, editor)})
        response = _create()
    messages.append({"role": "assistant", "content": response.content})
    return extract_text(response)
