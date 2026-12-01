import datetime as dt
import re

import pytest
from conftest import fake_message, text_block, tool_use_block

from python_claude.tools.datetime_tools import (
    add_duration_to_datetime,
    get_current_datetime,
    run_tool,
    run_tools,
)


def test_get_current_datetime_default_format():
    assert re.fullmatch(r"\d{2}-\d{2}-\d{4} \d{2}:\d{2}", get_current_datetime())


def test_get_current_datetime_custom_format():
    assert get_current_datetime("%Y") == str(dt.datetime.now().year)


def test_get_current_datetime_empty_format_raises():
    with pytest.raises(ValueError):
        get_current_datetime("")


@pytest.mark.parametrize(
    ("duration", "expected"),
    [
        (1, "02-01-2026 10:00"),
        (-1, "31-12-2025 10:00"),
        (1.5, "02-01-2026 22:00"),
        (60, "02-03-2026 10:00"),
    ],
)
def test_add_duration_to_datetime(duration, expected):
    assert add_duration_to_datetime("01-01-2026 10:00", duration) == expected


@pytest.mark.parametrize(("start", "duration"), [("", 1), ("01-01-2026 10:00", 0)])
def test_add_duration_rejects_empty_values(start, duration):
    with pytest.raises(ValueError):
        add_duration_to_datetime(start, duration)


def test_add_duration_rejects_wrong_date_format():
    with pytest.raises(ValueError):
        add_duration_to_datetime("2026-01-01", 1)


def test_run_tool_dispatches_by_name():
    result = run_tool("add_duration_to_datetime", {"start_date": "01-01-2026 00:00", "duration": 2})
    assert result == "03-01-2026 00:00"


def test_run_tool_unknown_name_raises():
    with pytest.raises(ValueError, match="Unknown tool"):
        run_tool("nope", {})


def test_run_tools_builds_success_and_error_results():
    message = fake_message(
        text_block("Let me check"),
        tool_use_block("get_current_datetime", {"datetime_format": "%Y"}, "id_ok"),
        tool_use_block("nope", {}, "id_err"),
        stop_reason="tool_use",
    )

    ok, error = run_tools(message)

    assert ok["tool_use_id"] == "id_ok"
    assert ok["is_error"] is False
    assert ok["content"] == str(dt.datetime.now().year)
    assert error["tool_use_id"] == "id_err"
    assert error["is_error"] is True
    assert error["content"].startswith("Error: Unknown tool")
