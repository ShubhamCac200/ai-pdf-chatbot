from services.embedding_service import generate_embedding
from services.vector_store_service import query_similar_chunks


def retrieve_relevant_chunks(
    question: str,
    document_id: str,
    embedding_model: str,
    persist_dir: str,
    collection_name: str,
    top_k: int = 3,
) -> list[dict]:
    """
    Embed a user question and retrieve the top-k most similar chunks for document_id.

    Input:
        question: natural language question string.
        document_id: ID of the uploaded PDF to search inside.
        embedding_model: must match the model used during ingestion.
        persist_dir: local ChromaDB folder path.
        collection_name: ChromaDB collection name.
        top_k: maximum number of chunks to return.

    Output:
        List of dicts containing chunk_id, document_id, page_number, text, and distance.
    """
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question cannot be empty.")

    query_embedding = generate_embedding(cleaned_question, model_name=embedding_model)

    return query_similar_chunks(
        persist_dir=persist_dir,
        collection_name=collection_name,
        document_id=document_id,
        query_embedding=query_embedding,
        top_k=top_k,
    )
