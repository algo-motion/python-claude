"""Create text embeddings with Voyage AI."""

# Standard library imports
from functools import cache
from typing import Literal

# Third-party imports
from voyageai.client import Client

# Project imports
from python_claude.config import load_env

# Constants
DEFAULT_EMBEDDING_MODEL = "voyage-3-large"


# Functions
@cache
def get_voyage_client() -> Client:
    """Return a shared Voyage client (reads VOYAGE_API_KEY), created on first use."""
    load_env()
    return Client()


def generate_embeddings(
    texts: list[str],
    input_type: Literal["document", "query"] = "document",
    model: str = DEFAULT_EMBEDDING_MODEL,
    client: Client | None = None,
) -> list[list[float]]:
    """Embed a list of texts.

    Args:
        texts: The texts to embed.
        input_type: ``"document"`` for stored chunks, ``"query"`` for search queries.
        model: Voyage embedding model.
        client: Optional Voyage client (defaults to the shared one).

    Returns:
        One embedding vector per text.
    """
    client = client or get_voyage_client()
    return client.embed(texts, model=model, input_type=input_type).embeddings
