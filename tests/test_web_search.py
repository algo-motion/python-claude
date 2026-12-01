from types import SimpleNamespace

from conftest import fake_message, text_block

from python_claude.tools.web_search import ask_with_web_search, format_citations


def citation(url):
    return SimpleNamespace(type="web_search_result_location", url=url)


def test_format_citations_numbers_unique_sources():
    content = [
        text_block("A", [citation("https://a")]),
        SimpleNamespace(type="server_tool_use"),
        text_block(" B", [citation("https://b"), citation("https://a")]),
        text_block(" C"),
    ]

    answer, sources = format_citations(content)

    assert answer == "A[1] B[2][1] C"
    assert sources == ["https://a", "https://b"]


def test_ask_with_web_search_sends_tool(fake_client):
    fake_client.messages.create.return_value = fake_message(text_block("Hi"))

    assert ask_with_web_search("Q", allowed_domains=["x.com"], client=fake_client) == ("Hi", [])
    tool = fake_client.messages.create.call_args.kwargs["tools"][0]
    assert tool["type"] == "web_search_20250305"
    assert tool["allowed_domains"] == ["x.com"]
