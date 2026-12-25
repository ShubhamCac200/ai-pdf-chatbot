import os
import chromadb
from chromadb.api.models.Collection import Collection

# Cache PersistentClient per directory so we do not reopen SQLite/HNSW repeatedly
_CLIENT_CACHE: dict[str, chromadb.PersistentClient] = {}


def get_chroma_collection(persist_dir: str, collection_name: str) -> Collection:
    """
    Open (or create) a persistent ChromaDB collection using cosine distance.

    In cosine distance:
        distance = 1 - cosine_similarity
        0.0  -> identical direction (closest match)
        1.0  -> unrelated
        2.0  -> opposite direction
    """
    os.makedirs(persist_dir, exist_ok=True)
    if persist_dir not in _CLIENT_CACHE:
        _CLIENT_CACHE[persist_dir] = chromadb.PersistentClient(path=persist_dir)

    client = _CLIENT_CACHE[persist_dir]
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def get_document_chunk_count(
    persist_dir: str,
    collection_name: str,
    document_id: str,
) -> int:
    """Return how many chunks are currently stored in ChromaDB for document_id."""
    collection = get_chroma_collection(persist_dir, collection_name)
    existing = collection.get(where={"document_id": document_id}, include=[])
    return len(existing.get("ids", []))


def add_document_chunks(
    persist_dir: str,
    collection_name: str,
    document_id: str,
    chunks: list[dict],
    embeddings: list[list[float]],
) -> int:
    """
    Store chunk texts, embeddings, and metadata in ChromaDB.

    Prevents duplicate ingestion by checking whether document_id already exists.
    Returns the number of chunks newly inserted (0 if already ingested).
    """
    if len(chunks) != len(embeddings):
        raise ValueError(
            f"Chunks count ({len(chunks)}) must match embeddings count ({len(embeddings)})."
        )

    if not chunks:
        return 0

    existing_count = get_document_chunk_count(persist_dir, collection_name, document_id)
    if existing_count > 0:
        return 0

    collection = get_chroma_collection(persist_dir, collection_name)

    ids = [chunk["chunk_id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [
        {
            "document_id": chunk["document_id"],
            "page_number": chunk["page_number"],
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )
    return len(ids)


def query_similar_chunks(
    persist_dir: str,
    collection_name: str,
    document_id: str,
    query_embedding: list[float],
    top_k: int = 3,
) -> list[dict]:
    """
    Search ChromaDB for the top-k chunks closest to query_embedding,
    strictly filtered to the given document_id.
    """
    if top_k <= 0:
        raise ValueError("top_k must be greater than 0.")

    collection = get_chroma_collection(persist_dir, collection_name)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"document_id": document_id},
        include=["documents", "metadatas", "distances"],
    )

    ids = results.get("ids", [[]])[0]
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    matches: list[dict] = []
    for chunk_id, text, metadata, distance in zip(ids, documents, metadatas, distances):
        matches.append(
            {
                "chunk_id": chunk_id,
                "document_id": metadata["document_id"],
                "page_number": metadata["page_number"],
                "text": text,
                # Lower distance = closer vector match (NOT a confidence percentage)
                "distance": round(float(distance), 4),
            }
        )

    return matches


def delete_document_chunks(
    persist_dir: str,
    collection_name: str,
    document_id: str,
) -> int:
    """Delete all stored chunks for document_id from ChromaDB. Returns deleted count."""
    existing_count = get_document_chunk_count(persist_dir, collection_name, document_id)
    if existing_count == 0:
        return 0

    collection = get_chroma_collection(persist_dir, collection_name)
    collection.delete(where={"document_id": document_id})
    return existing_count
