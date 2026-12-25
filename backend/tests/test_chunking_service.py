import os
import sys
import pytest

# Allow importing backend modules when running pytest from backend/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.chunking_service import (
    ChunkingValidationError,
    chunk_pages,
    chunk_text,
)


def test_chunk_text_with_overlap():
    text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"  # 26 characters
    chunks = chunk_text(text, chunk_size=10, chunk_overlap=3)

    # step = 10 - 3 = 7
    assert chunks == [
        "ABCDEFGHIJ",  # 0..10
        "HIJKLMNOPQ",  # 7..17
        "OPQRSTUVWX",  # 14..24
        "VWXYZ",       # 21..26
    ]


def test_chunk_text_shorter_than_chunk_size():
    text = "Short policy text."
    chunks = chunk_text(text, chunk_size=100, chunk_overlap=20)
    assert chunks == ["Short policy text."]


def test_chunk_text_empty_or_whitespace():
    assert chunk_text("", chunk_size=50, chunk_overlap=10) == []
    assert chunk_text("   \n\t  ", chunk_size=50, chunk_overlap=10) == []


def test_chunk_text_zero_overlap():
    chunks = chunk_text("0123456789ABCDEF", chunk_size=8, chunk_overlap=0)
    assert chunks == ["01234567", "89ABCDEF"]


def test_chunk_pages_preserves_metadata_and_skips_empty_pages():
    pages = [
        {"page_number": 1, "text": "ABCDEFGHIJKL"},
        {"page_number": 2, "text": "   "},
        {"page_number": 3, "text": "MNOPQRSTUV"},
    ]
    chunks = chunk_pages(document_id="doc1", pages=pages, chunk_size=8, chunk_overlap=2)

    assert len(chunks) == 4
    assert chunks[0] == {
        "chunk_id": "doc1_p1_c0",
        "document_id": "doc1",
        "page_number": 1,
        "text": "ABCDEFGH",
    }
    assert chunks[1]["page_number"] == 1
    assert chunks[1]["text"] == "GHIJKL"
    assert chunks[2]["page_number"] == 3
    assert chunks[2]["chunk_id"] == "doc1_p3_c0"


@pytest.mark.parametrize(
    "chunk_size,chunk_overlap",
    [
        (0, 0),
        (-10, 0),
        (10, -1),
        (10, 10),
        (10, 15),
        (True, 0),
        (10, False),
    ],
)
def test_invalid_chunk_parameters_raise_error(chunk_size, chunk_overlap):
    with pytest.raises(ChunkingValidationError):
        chunk_text("Some sample text", chunk_size=chunk_size, chunk_overlap=chunk_overlap)
