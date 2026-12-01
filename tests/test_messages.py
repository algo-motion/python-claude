from conftest import fake_message, text_block, tool_use_block

from python_claude.messages import extract_text


def test_extract_text_joins_text_blocks_only():
    message = fake_message(text_block("Hello "), tool_use_block("t", {}), text_block("world"))
    assert extract_text(message) == "Hello world"


def test_extract_text_without_text_blocks_returns_empty_string():
    assert extract_text(fake_message(tool_use_block("t", {}))) == ""
