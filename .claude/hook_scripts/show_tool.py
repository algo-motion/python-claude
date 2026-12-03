"""PreToolUse hook: show which tool Claude Code is about to call.

Claude Code passes the hook event as JSON on stdin. This script prints a short summary of the
tool name and its main argument as a ``systemMessage`` so it appears in the Claude Code UI.
"""

# Standard library imports
import json
import sys

# Constants
MAX_DETAIL_LENGTH = 120

# Input keys that best describe what a tool call does, checked in order.
DETAIL_KEYS = ("command", "file_path", "pattern", "url", "query", "description", "prompt")


# Functions
def describe_tool_call(event: dict) -> str:
    """Build a one-line description of a tool call.

    Args:
        event: The hook event parsed from stdin.

    Returns:
        A string such as ``"🔧 Bash: ls -la"``.
    """
    tool_name = event.get("tool_name", "<unknown>")
    tool_input = event.get("tool_input") or {}

    detail = next((str(tool_input[key]) for key in DETAIL_KEYS if tool_input.get(key)), "")
    detail = " ".join(detail.split())
    if len(detail) > MAX_DETAIL_LENGTH:
        detail = detail[: MAX_DETAIL_LENGTH - 3] + "..."

    return f"🔧 {tool_name}: {detail}" if detail else f"🔧 {tool_name}"


def main() -> int:
    """Read the hook event from stdin and print the tool summary.

    Returns:
        The process exit code (always 0 so the tool call is never blocked).
    """
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0

    print(json.dumps({"systemMessage": describe_tool_call(event)}, ensure_ascii=False))
    return 0


# Main
if __name__ == "__main__":
    sys.exit(main())
