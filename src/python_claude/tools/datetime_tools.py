"""Date/time tools that Claude can call, with their schemas and a dispatcher."""

# Standard library imports
import datetime as dt
from collections.abc import Callable
from typing import Any

# Third-party imports
from anthropic.types import ToolParam, ToolResultBlockParam

# Constants
DATETIME_FORMAT = "%d-%m-%Y %H:%M"


# Functions
def get_current_datetime(datetime_format: str = DATETIME_FORMAT) -> str:
    """Return the current local date and time as a formatted string.

    Args:
        datetime_format: A ``strftime`` format string.

    Raises:
        ValueError: If the format is empty.
    """
    if not datetime_format:
        raise ValueError("Format must not be empty")
    return dt.datetime.now().strftime(datetime_format)


def add_duration_to_datetime(start_date: str, duration: float) -> str:
    """Add a number of days to a date and return it in ``DATETIME_FORMAT``.

    Args:
        start_date: Start date in ``DD-MM-YYYY HH:MM`` format.
        duration: Number of days to add; negative to go back, decimals allowed.

    Raises:
        ValueError: If an argument is empty/zero or the date cannot be parsed.
    """
    if not duration:
        raise ValueError("Duration must not be empty")
    if not start_date:
        raise ValueError("Start date must not be empty")
    result_date = dt.datetime.strptime(start_date, DATETIME_FORMAT) + dt.timedelta(days=duration)
    return result_date.strftime(DATETIME_FORMAT)


GET_CURRENT_DATETIME_SCHEMA = ToolParam(
    {
        "name": "get_current_datetime",
        "description": (
            "Returns the current date and time from the server's local clock as a formatted "
            "string. Use it whenever the answer depends on the current date or time. "
            "No timezone info is included, and it cannot convert or parse other dates."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "datetime_format": {
                    "type": "string",
                    "description": (
                        "Python strftime format. Default '%d-%m-%Y %H:%M' "
                        "(e.g. '12-11-2026 14:30'). "
                        "Examples: '%Y-%m-%d', '%H:%M:%S', '%A, %d %B %Y'."
                    ),
                    "default": DATETIME_FORMAT,
                    "minLength": 1,
                }
            },
            "required": [],
            "additionalProperties": False,
        },
    }
)

ADD_DURATION_TO_DATETIME_SCHEMA = ToolParam(
    {
        "name": "add_duration_to_datetime",
        "description": (
            "Adds a number of days to a given date and time, and returns the result in "
            "'DD-MM-YYYY HH:MM' format. Use it to calculate a future or past date, "
            "e.g. 'what date is 30 days from now'. Use a negative duration to go back in "
            "time. Months and years are not supported, convert them to days."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": (
                        "Start date and time in the exact format 'DD-MM-YYYY HH:MM' "
                        "(e.g. '12-11-2026 14:30'). Time is required, use '00:00' if unknown."
                    ),
                },
                "duration": {
                    "type": "number",
                    "description": (
                        "Number of days to add. Must not be 0. "
                        "Negative to subtract, decimals allowed (e.g. 1.5 = 1 day 12 hours)."
                    ),
                },
            },
            "required": ["start_date", "duration"],
            "additionalProperties": False,
        },
    }
)

TOOL_FUNCTIONS: dict[str, Callable[..., str]] = {
    "get_current_datetime": get_current_datetime,
    "add_duration_to_datetime": add_duration_to_datetime,
}
TOOL_SCHEMAS: list[ToolParam] = [GET_CURRENT_DATETIME_SCHEMA, ADD_DURATION_TO_DATETIME_SCHEMA]


def run_tool(tool_name: str, tool_input: dict[str, Any]) -> str:
    """Run one tool by name.

    Raises:
        ValueError: If the tool name is unknown.
    """
    tool_function = TOOL_FUNCTIONS.get(tool_name)
    if tool_function is None:
        raise ValueError(f"Unknown tool: {tool_name}")
    return tool_function(**tool_input)


def run_tools(message: Any) -> list[ToolResultBlockParam]:
    """Run every tool_use block in a message and build the tool_result blocks.

    Tool errors are reported back to Claude with ``is_error=True`` instead of raising.
    """
    tool_results = []
    for block in message.content:
        if block.type != "tool_use":
            continue
        try:
            content = run_tool(block.name, block.input)
            is_error = False
        except Exception as error:
            content = f"Error: {error}"
            is_error = True
        tool_results.append(
            ToolResultBlockParam(
                type="tool_result",
                tool_use_id=block.id,
                content=content,
                is_error=is_error,
            )
        )
    return tool_results
