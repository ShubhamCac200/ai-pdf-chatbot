from flask import Blueprint, current_app, jsonify, request

from services.llm_service import (
    NOT_FOUND_MESSAGE,
    LLMServiceError,
    generate_grounded_answer,
)
from services.pdf_service import is_valid_document_id
from services.retrieval_service import retrieve_relevant_chunks
from services.vector_store_service import get_document_chunk_count

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/api/chat/ask", methods=["POST"])
def ask_question():
    """
    Full RAG pipeline:
      1. Validate document_id and question.
      2. Retrieve top-k relevant chunks from ChromaDB.
      3. Filter by relevance distance threshold.
      4. Build grounded prompt and call the LLM.
      5. Return answer + source citations derived from retrieved chunks.
    """
    data = request.get_json(silent=True) or {}
    document_id = data.get("document_id", "")
    question = data.get("question", "")

    if not isinstance(document_id, str) or not is_valid_document_id(document_id):
        return jsonify(
            {"error": "Validation error", "message": "A valid 'document_id' is required."}
        ), 400

    if not isinstance(question, str) or not question.strip():
        return jsonify(
            {"error": "Validation error", "message": "A non-empty 'question' string is required."}
        ), 400

    persist_dir = current_app.config["CHROMA_PERSIST_DIR"]
    collection_name = current_app.config["CHROMA_COLLECTION_NAME"]

    chunk_count = get_document_chunk_count(persist_dir, collection_name, document_id)
    if chunk_count == 0:
        return jsonify(
            {"error": "Not found", "message": "Document not found in vector store."}
        ), 404

    top_k = min(current_app.config["DEFAULT_TOP_K"], chunk_count)
    retrieved = retrieve_relevant_chunks(
        question=question,
        document_id=document_id,
        embedding_model=current_app.config["EMBEDDING_MODEL"],
        persist_dir=persist_dir,
        collection_name=collection_name,
        top_k=top_k,
    )

    max_distance = current_app.config["MAX_RELEVANCE_DISTANCE"]
    relevant_chunks = [chunk for chunk in retrieved if chunk["distance"] <= max_distance]

    show_context = current_app.config["SHOW_RETRIEVED_CONTEXT"]

    # If no chunk is close enough, return "not found" without calling the LLM
    if not relevant_chunks:
        response_body = {
            "answer": NOT_FOUND_MESSAGE,
            "sources": [],
        }
        if show_context:
            response_body["retrieved_context"] = retrieved
        return jsonify(response_body), 200

    try:
        answer = generate_grounded_answer(
            question=question,
            context_chunks=relevant_chunks,
            api_key=current_app.config["LLM_API_KEY"],
            base_url=current_app.config["LLM_BASE_URL"],
            model=current_app.config["LLM_MODEL"],
            timeout_seconds=current_app.config["LLM_TIMEOUT_SECONDS"],
        )
    except LLMServiceError as exc:
        return jsonify(
            {
                "error": "LLM service error",
                "message": str(exc),
            }
        ), 502

    # Build source citations directly from retrieved metadata (never invented by the LLM)
    sources = (
        []
        if answer == NOT_FOUND_MESSAGE
        else [
            {
                "page_number": chunk["page_number"],
                "chunk_id": chunk["chunk_id"],
            }
            for chunk in relevant_chunks
        ]
    )

    response_body = {
        "answer": answer,
        "sources": sources,
    }
    if show_context:
        response_body["retrieved_context"] = relevant_chunks

    return jsonify(response_body), 200
