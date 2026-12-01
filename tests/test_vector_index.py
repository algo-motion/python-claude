import math

import pytest

from python_claude.rag.vector_index import VectorIndex


@pytest.fixture
def index():
    store = VectorIndex()
    store.add_vector([1.0, 0.0], {"content": "east"})
    store.add_vector([0.0, 1.0], {"content": "north"})
    store.add_vector([-1.0, 0.0], {"content": "west"})
    return store


def test_cosine_search_orders_by_distance(index):
    results = index.search([1.0, 0.1], k=2)
    assert [doc["content"] for doc, _ in results] == ["east", "north"]
    assert results[0][1] < results[1][1]


def test_euclidean_search():
    store = VectorIndex(distance_metric="euclidean")
    store.add_vector([0, 0], {"content": "origin"})
    store.add_vector([3, 4], {"content": "far"})

    (doc, distance), *_ = store.search([3, 4])

    assert doc["content"] == "far"
    assert distance == 0


def test_cosine_distance_with_zero_vectors():
    store = VectorIndex()
    assert store._cosine_distance([0, 0], [0, 0]) == 0.0
    assert store._cosine_distance([0, 0], [1, 0]) == 1.0
    assert math.isclose(store._cosine_distance([1, 0], [-1, 0]), 2.0)


def test_invalid_metric_raises():
    with pytest.raises(ValueError):
        VectorIndex(distance_metric="manhattan")


def test_empty_index_returns_no_results():
    assert VectorIndex().search([1.0, 2.0]) == []


def test_dimension_mismatch_raises(index):
    with pytest.raises(ValueError, match="Inconsistent vector dimension"):
        index.add_vector([1.0, 2.0, 3.0], {"content": "x"})
    with pytest.raises(ValueError, match="dimension mismatch"):
        index.search([1.0, 2.0, 3.0])


def test_k_must_be_positive(index):
    with pytest.raises(ValueError):
        index.search([1.0, 0.0], k=0)


@pytest.mark.parametrize(
    ("vector", "document", "error"),
    [
        ("abc", {"content": "x"}, TypeError),
        ([1.0, 0.0], "not a dict", TypeError),
        ([1.0, 0.0], {"text": "x"}, ValueError),
    ],
)
def test_add_vector_validates_input(index, vector, document, error):
    with pytest.raises(error):
        index.add_vector(vector, document)


def test_add_document_and_string_query_use_embedding_fn():
    store = VectorIndex(embedding_fn=lambda text: [float(len(text)), 1.0])
    store.add_document({"content": "aa"})
    store.add_document({"content": "aaaaaaaaaa"})

    (doc, _), *_ = store.search("aaaaaaaaab")

    assert doc["content"] == "aaaaaaaaaa"
    assert len(store) == 2
    assert "count=2" in repr(store)


def test_string_query_without_embedding_fn_raises(index):
    with pytest.raises(ValueError):
        index.search("query")
    with pytest.raises(ValueError):
        index.add_document({"content": "x"})
