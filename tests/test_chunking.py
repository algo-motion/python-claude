import pytest

from python_claude.rag.chunking import chunk_by_section, chunk_by_size, load_text


@pytest.mark.parametrize(
    ("text", "size", "overlap", "expected"),
    [
        ("123456", 3, 2, ["123", "234", "345", "456"]),
        ("123456", 3, 0, ["123", "456"]),
        ("1234567", 3, 0, ["123", "456", "7"]),
        ("12", 5, 1, ["12"]),
        ("", 3, 1, [""]),
    ],
)
def test_chunk_by_size(text, size, overlap, expected):
    assert chunk_by_size(text, size, overlap) == expected


@pytest.mark.parametrize(("size", "overlap"), [(0, 0), (3, -1), (3, 3), (3, 4)])
def test_chunk_by_size_invalid_arguments(size, overlap):
    with pytest.raises(ValueError):
        chunk_by_size("abc", size, overlap)


def test_chunk_by_section_splits_on_level_two_headings():
    text = "# Title\nintro\n## One\nfirst\n### Sub\nsub\n## Two\nsecond"
    assert chunk_by_section(text) == [
        "# Title\nintro",
        "One\nfirst\n### Sub\nsub",
        "Two\nsecond",
    ]


def test_load_text_reads_utf8(tmp_path):
    path = tmp_path / "doc.md"
    path.write_text("café", encoding="utf-8")
    assert load_text(path) == "café"
