class ChunkingValidationError(ValueError):
    """Raised when chunk_size or chunk_overlap parameters are invalid."""


def validate_chunk_params(chunk_size: int, chunk_overlap: int) -> None:
    """Validate chunk_size and chunk_overlap before splitting text."""
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise ChunkingValidationError("chunk_size must be an integer.")
    if not isinstance(chunk_overlap, int) or isinstance(chunk_overlap, bool):
        raise ChunkingValidationError("chunk_overlap must be an integer.")
    if chunk_size <= 0:
        raise ChunkingValidationError("chunk_size must be greater than 0.")
    if chunk_overlap < 0:
        raise ChunkingValidationError("chunk_overlap cannot be negative.")
    if chunk_overlap >= chunk_size:
        raise ChunkingValidationError(
            "chunk_overlap must be strictly smaller than chunk_size."
        )


def chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
    """
    Split a single string into overlapping character-based chunks.

    Example:
        text length = 25, chunk_size = 10, chunk_overlap = 3
        step = chunk_size - chunk_overlap = 7
        Chunk 0: text[0:10]
        Chunk 1: text[7:17]
        Chunk 2: text[14:24]
        Chunk 3: text[21:25]
    """
    validate_chunk_params(chunk_size, chunk_overlap)

    cleaned = text.strip()
    if not cleaned:
        return []

    chunks: list[str] = []
    step = chunk_size - chunk_overlap
    start = 0

    while start < len(cleaned):
        end = start + chunk_size
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(cleaned):
            break
        start += step

    return chunks


def chunk_pages(
    document_id: str,
    pages: list[dict],
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> list[dict]:
    """
    Split extracted PDF pages into chunk dicts while preserving page metadata.

    Each returned chunk has:
        - chunk_id: unique ID within the document (e.g. "<doc_id>_p1_c0")
        - document_id: owning document ID
        - page_number: 1-based page number the chunk came from
        - text: chunk text content
    """
    validate_chunk_params(chunk_size, chunk_overlap)

    all_chunks: list[dict] = []

    for page in pages:
        page_number = page["page_number"]
        page_text = page.get("text", "")
        text_pieces = chunk_text(page_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)

        for chunk_index, piece in enumerate(text_pieces):
            chunk_id = f"{document_id}_p{page_number}_c{chunk_index}"
            all_chunks.append(
                {
                    "chunk_id": chunk_id,
                    "document_id": document_id,
                    "page_number": page_number,
                    "text": piece,
                }
            )

    return all_chunks
