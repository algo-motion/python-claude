"""Shared configuration: paths, default model settings and API clients."""

# Standard library imports
import os
from functools import cache
from pathlib import Path

# Third-party imports
import anthropic
from dotenv import load_dotenv

# Constants
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_MAX_TOKENS = 10000


# Functions
@cache
def load_env() -> None:
    """Load variables from the project's .env file (only once)."""
    load_dotenv(PROJECT_ROOT / ".env")


@cache
def get_client() -> anthropic.Anthropic:
    """Return a shared Anthropic client, created on first use."""
    load_env()
    return anthropic.Anthropic()


def require_env(name: str) -> str:
    """Return the value of an environment variable.

    Args:
        name: Name of the environment variable.

    Returns:
        The variable's value.

    Raises:
        RuntimeError: If the variable is missing or empty.
    """
    load_env()
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Environment variable {name} is not set (add it to .env)")
    return value
