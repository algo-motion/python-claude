"""Ask Claude a question using the server-side web search tool."""

# Standard library imports
from typing import Any

# Third-party imports
import anthropic
from anthropic.types import WebSearchTool20250305Param

# Project imports
from python_claude.config import DEFAULT_MAX_TOKENS, DEFAULT_MODEL, get_client

# Constants
DEFAULT_ALLOWED_DOMAINS = ["claude.com"]
MAX_SEARCHES = 5


# Functions
def format_citations(content: list[Any]) -> tuple[str, list[str]]:
    """Build the answer text with numbered citation markers.

    Args:
        content: The content blocks of a response.

    Returns:
        The answer text (with ``[n]`` markers) and the list of unique source URLs.
    """
    answer, sources = "", []
    for block in content:
        if block.type != "text":
            continue
        answer += block.text
        for citation in block.citations or []:
            if citation.type != "web_search_result_location":
                continue
            if citation.url not in sources:
                sources.append(citation.url)
            answer += f"[{sources.index(citation.url) + 1}]"
    return answer, sources


def ask_with_web_search(
    question: str,
    allowed_domains: list[str] | None = None,
    client: anthropic.Anthropic | None = None,
    model: str = DEFAULT_MODEL,
) -> tuple[str, list[str]]:
    """Ask a question and let Claude search the web.

    Returns:
        The answer text with citation markers and the list of source URLs.
    """
    client = client or get_client()
    web_search_tool = WebSearchTool20250305Param(
        type="web_search_20250305",
        name="web_search",
        max_uses=MAX_SEARCHES,
        allowed_domains=allowed_domains or DEFAULT_ALLOWED_DOMAINS,
    )
    response = client.messages.create(
        model=model,
        max_tokens=DEFAULT_MAX_TOKENS,
        messages=[{"role": "user", "content": question}],
        tools=[web_search_tool],
    )
    return format_citations(response.content)
