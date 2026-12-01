"""Structured data extraction with Pydantic models."""

# Standard library imports
from pathlib import Path

# Third-party imports
import anthropic
from pydantic import BaseModel

# Project imports
from python_claude.config import DEFAULT_MAX_TOKENS, DEFAULT_MODEL, get_client


# Classes
class Address(BaseModel):
    city: str
    street: str


class User(BaseModel):
    name: str
    age: int
    address: Address


# Functions
def extract_user(
    file_path: Path, client: anthropic.Anthropic | None = None, model: str = DEFAULT_MODEL
) -> User:
    """Extract user information from a text file into a ``User`` model."""
    client = client or get_client()
    with open(file_path, encoding="utf-8") as file:
        content = file.read()
    response = client.messages.parse(
        model=model,
        max_tokens=DEFAULT_MAX_TOKENS,
        messages=[
            {
                "role": "user",
                "content": f"Extract the user information from this content:\n\n{content}",
            }
        ],
        output_format=User,
    )
    return response.parsed_output
