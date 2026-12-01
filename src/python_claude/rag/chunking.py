"""Split documents into chunks for retrieval."""

# Standard library imports
import re
from pathlib import Path

# Constants
SECTION_PATTERN = r"\n## "


# Functions
def load_text(path: Path) -> str:
    """Read a UTF-8 text file."""
    with open(path, encoding="utf-8") as file:
        return file.read()


def chunk_by_size(text: str, chunk_size: int, overlap_size: int) -> list[str]:
    """Split text into fixed-size chunks that overlap.

    Each chunk starts ``overlap_size`` characters before the end of the
    previous one, so neighboring chunks share some text.

    Args:
        text: The text to split.
        chunk_size: Maximum number of characters in each chunk.
        overlap_size: Number of characters shared by two neighboring chunks.

    Returns:
        The chunks, in the order they appear in the text.

    Raises:
        ValueError: If ``chunk_size <= 0``, ``overlap_size < 0`` or
            ``overlap_size >= chunk_size``.
    """
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than 0")
    if overlap_size < 0:
        raise ValueError("Overlap size must not be negative")
    if overlap_size >= chunk_size:
        raise ValueError("Overlap size must be less than chunk size")
    start, end = 0, chunk_size
    chunks = [text[start:end]]
    while end < len(text):
        start = end - overlap_size
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
    return chunks


def chunk_by_section(text: str) -> list[str]:
    """Split Markdown text at each level-2 heading.

    The text before the first ``## `` heading becomes the first chunk. The
    ``## `` marker itself is removed, so each section chunk starts with its
    heading text.
    """
    return re.split(SECTION_PATTERN, text)
