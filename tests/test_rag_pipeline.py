from unittest.mock import MagicMock

from python_claude.rag.embeddings import generate_embeddings
from python_claude.rag.pipeline import build_index, search

KEYWORDS = ["price", "transport", "school"]
DOCUMENT = (
    "# Report\nintro\n"
    "## Prices\nprice price price\n"
    "## Transport\ntransport transport metro\n"
    "## Schools\nschool school"
)


def fake_embed(texts, input_type):
    """Embed each text as keyword counts so similar topics are close."""
    return [[float(text.lower().count(word)) + 0.01 for word in KEYWORDS] for text in texts]


def test_build_index_adds_one_vector_per_section():
    assert len(build_index(DOCUMENT, fake_embed)) == 4


def test_search_returns_most_relevant_section():
    index = build_index(DOCUMENT, fake_embed)

    results = search(index, "What about transport?", fake_embed, k=1)

    assert results[0][0]["content"].startswith("Transport")


def test_generate_embeddings_passes_input_type():
    client = MagicMock()
    client.embed.return_value.embeddings = [[0.1, 0.2]]

    assert generate_embeddings(["q"], input_type="query", client=client) == [[0.1, 0.2]]
    assert client.embed.call_args.kwargs["input_type"] == "query"
