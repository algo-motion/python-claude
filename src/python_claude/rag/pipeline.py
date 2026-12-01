"""A minimal retrieval pipeline: chunk, embed, index and search."""

# Standard library imports
from collections.abc import Callable
from typing import Any

# Project imports
from python_claude.rag.chunking import chunk_by_section
from python_claude.rag.vector_index import VectorIndex

# Constants
EmbedFn = Callable[[list[str], str], list[list[float]]]


# Functions
def build_index(text: str, embed_fn: EmbedFn) -> VectorIndex:
    """Split a Markdown document by section and index every chunk.

    Args:
        text: The document text.
        embed_fn: ``embed_fn(texts, input_type)`` returning one vector per text.
    """
    chunks = chunk_by_section(text)
    index = VectorIndex()
    for embedding, chunk in zip(embed_fn(chunks, "document"), chunks, strict=True):
        index.add_vector(embedding, {"content": chunk})
    return index


def search(
    index: VectorIndex, question: str, embed_fn: EmbedFn, k: int = 2
) -> list[tuple[dict[str, Any], float]]:
    """Return the ``k`` chunks closest to the question, as ``(document, distance)``."""
    query_vector = embed_fn([question], "query")[0]
    return index.search(query_vector, k)
