from unittest.mock import MagicMock

import pytest
from conftest import fake_message, text_block, tool_use_block

from python_claude.tools.text_editor import TEXT_EDITOR_TOOL, TextEditor, run_editor_agent


@pytest.fixture
def editor(tmp_path):
    (tmp_path / "notes.txt").write_text("one\ntwo\nthree\n", encoding="utf-8")
    return TextEditor(tmp_path)


def test_view_file_with_line_numbers(editor):
    assert editor.handle({"command": "view", "path": "notes.txt"}) == "1: one\n2: two\n3: three"


@pytest.mark.parametrize(
    ("view_range", "expected"), [([2, 3], "2: two\n3: three"), ([2, -1], "2: two\n3: three")]
)
def test_view_file_range(editor, view_range, expected):
    result = editor.handle({"command": "view", "path": "notes.txt", "view_range": view_range})
    assert result == expected


def test_view_directory_lists_entries(editor, tmp_path):
    (tmp_path / "a.md").write_text("", encoding="utf-8")
    assert editor.handle({"command": "view", "path": "."}) == "a.md\nnotes.txt"


def test_str_replace_unique_match(editor, tmp_path):
    result = editor.handle(
        {"command": "str_replace", "path": "notes.txt", "old_str": "two", "new_str": "2"}
    )
    assert result == "Successfully replaced text"
    assert (tmp_path / "notes.txt").read_text(encoding="utf-8") == "one\n2\nthree\n"


@pytest.mark.parametrize(("old_str", "message"), [("four", "No match"), ("o", "Found 2 matches")])
def test_str_replace_requires_exactly_one_match(editor, old_str, message):
    with pytest.raises(ValueError, match=message):
        editor.handle({"command": "str_replace", "path": "notes.txt", "old_str": old_str})


def test_create_makes_parent_directories(editor, tmp_path):
    editor.handle({"command": "create", "path": "sub/dir/new.txt", "file_text": "hi"})
    assert (tmp_path / "sub/dir/new.txt").read_text(encoding="utf-8") == "hi"


@pytest.mark.parametrize(
    ("insert_line", "expected"), [(0, "zero\none\ntwo\nthree\n"), (2, "one\ntwo\nzero\nthree\n")]
)
def test_insert(editor, tmp_path, insert_line, expected):
    editor.handle(
        {
            "command": "insert",
            "path": "notes.txt",
            "insert_line": insert_line,
            "insert_text": "zero",
        }
    )
    assert (tmp_path / "notes.txt").read_text(encoding="utf-8") == expected


def test_path_outside_base_dir_is_rejected(editor):
    with pytest.raises(ValueError, match="outside the project"):
        editor.handle({"command": "view", "path": "../secret.txt"})


def test_unknown_command_raises(editor):
    with pytest.raises(ValueError, match="Unknown command"):
        editor.handle({"command": "delete", "path": "notes.txt"})


def test_agent_runs_tools_until_final_answer(editor):
    client = MagicMock()
    client.messages.create.side_effect = [
        fake_message(
            tool_use_block("str_replace_based_edit_tool", {"command": "view", "path": "notes.txt"}),
            stop_reason="tool_use",
        ),
        fake_message(
            tool_use_block("str_replace_based_edit_tool", {"command": "bad", "path": "notes.txt"}),
            stop_reason="tool_use",
        ),
        fake_message(text_block("The file has 3 lines")),
    ]
    messages = []

    answer = run_editor_agent("How many lines?", messages, editor, client=client)

    assert answer == "The file has 3 lines"
    assert client.messages.create.call_count == 3
    assert client.messages.create.call_args.kwargs["tools"] == [TEXT_EDITOR_TOOL]
    first_result, second_result = messages[2]["content"][0], messages[4]["content"][0]
    assert first_result["is_error"] is False
    assert first_result["content"].startswith("1: one")
    assert second_result["is_error"] is True
    assert messages[-1]["role"] == "assistant"
