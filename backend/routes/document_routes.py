import os
import uuid
from flask import Blueprint, current_app, jsonify, request

from services.chunking_service import chunk_pages
from services.embedding_service import generate_embeddings
from services.pdf_service import (
    PDFExtractionError,
    PDFValidationError,
    extract_text_from_pdf,
    extract_text_from_pdf_bytes,
    is_valid_document_id,
    validate_pdf_upload,
)
from services.retrieval_service import retrieve_relevant_chunks
from services.vector_store_service import (
    add_document_chunks,
    delete_document_chunks,
    get_document_chunk_count,
)

document_bp = Blueprint("documents", __name__)


@document_bp.route("/api/documents/upload", methods=["POST"])
def upload_document():
    """Ingest a PDF: validate -> extract text -> chunk -> embed -> store in ChromaDB."""
    if "file" not in request.files:
        return jsonify(
            {
                "error": "Validation error",
                "message": "Missing file field. Upload a PDF using form-data key 'file'.",
            }
        ), 400

    uploaded_file = request.files["file"]

    try:
        safe_filename, file_size = validate_pdf_upload(
            file=uploaded_file,
            allowed_extensions=current_app.config["ALLOWED_EXTENSIONS"],
            max_size_bytes=current_app.config["MAX_CONTENT_LENGTH"],
        )
    except PDFValidationError as exc:
        return jsonify({"error": "Validation error", "message": str(exc)}), 400

    # Extract and validate in memory BEFORE writing anything to disk
    document_id = uuid.uuid4().hex
    uploaded_file.stream.seek(0)
    pdf_bytes = uploaded_file.stream.read()

    try:
        extracted = extract_text_from_pdf_bytes(
            pdf_bytes=pdf_bytes,
            document_id=document_id,
        )
    except PDFExtractionError as exc:
        return jsonify({"error": "Extraction error", "message": str(exc)}), 400

    # Only save the PDF to disk after it is confirmed readable and contains text
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    saved_path = os.path.join(upload_folder, f"{document_id}.pdf")
    with open(saved_path, "wb") as f:
        f.write(pdf_bytes)

    # Chunk extracted pages while keeping page_number metadata
    chunks = chunk_pages(
        document_id=document_id,
        pages=extracted["pages"],
        chunk_size=current_app.config["CHUNK_SIZE"],
        chunk_overlap=current_app.config["CHUNK_OVERLAP"],
    )

    # Batch-embed all chunk texts using the configured local model
    chunk_texts = [chunk["text"] for chunk in chunks]
    embeddings = generate_embeddings(
        texts=chunk_texts,
        model_name=current_app.config["EMBEDDING_MODEL"],
    )

    # Store chunks and embeddings in ChromaDB
    inserted_count = add_document_chunks(
        persist_dir=current_app.config["CHROMA_PERSIST_DIR"],
        collection_name=current_app.config["CHROMA_COLLECTION_NAME"],
        document_id=document_id,
        chunks=chunks,
        embeddings=embeddings,
    )

    return jsonify(
        {
            "message": "PDF uploaded, processed, and indexed in ChromaDB successfully.",
            "document_id": document_id,
            "filename": safe_filename,
            "size_bytes": file_size,
            "total_pages": extracted["total_pages"],
            "empty_pages": extracted["empty_pages"],
            "total_chunks": inserted_count,
        }
    ), 201


@document_bp.route("/api/documents/<document_id>", methods=["GET"])
def get_document(document_id: str):
    """Return extracted page-by-page text and indexed chunk count for a document."""
    if not is_valid_document_id(document_id):
        return jsonify({"error": "Validation error", "message": "Invalid document_id format."}), 400

    pdf_path = os.path.join(current_app.config["UPLOAD_FOLDER"], f"{document_id}.pdf")
    if not os.path.exists(pdf_path):
        return jsonify({"error": "Not found", "message": "Document not found."}), 404

    try:
        extracted = extract_text_from_pdf(pdf_path=pdf_path, document_id=document_id)
    except PDFExtractionError as exc:
        return jsonify({"error": "Extraction error", "message": str(exc)}), 400

    chunk_count = get_document_chunk_count(
        persist_dir=current_app.config["CHROMA_PERSIST_DIR"],
        collection_name=current_app.config["CHROMA_COLLECTION_NAME"],
        document_id=document_id,
    )
    extracted["chunk_count"] = chunk_count
    return jsonify(extracted), 200


@document_bp.route("/api/documents/<document_id>/retrieve", methods=["POST"])
def retrieve_document_chunks(document_id: str):
    """
    Learning/debug endpoint: return top-k retrieved chunks and cosine distances
    WITHOUT calling the LLM.
    """
    if not is_valid_document_id(document_id):
        return jsonify({"error": "Validation error", "message": "Invalid document_id format."}), 400

    data = request.get_json(silent=True) or {}
    question = data.get("question", "")
    if not isinstance(question, str) or not question.strip():
        return jsonify(
            {"error": "Validation error", "message": "A non-empty 'question' string is required."}
        ), 400

    top_k = data.get("top_k", current_app.config["DEFAULT_TOP_K"])
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0 or top_k > 20:
        return jsonify(
            {"error": "Validation error", "message": "'top_k' must be an integer between 1 and 20."}
        ), 400

    chunk_count = get_document_chunk_count(
        persist_dir=current_app.config["CHROMA_PERSIST_DIR"],
        collection_name=current_app.config["CHROMA_COLLECTION_NAME"],
        document_id=document_id,
    )
    if chunk_count == 0:
        return jsonify({"error": "Not found", "message": "Document not found in vector store."}), 404

    results = retrieve_relevant_chunks(
        question=question,
        document_id=document_id,
        embedding_model=current_app.config["EMBEDDING_MODEL"],
        persist_dir=current_app.config["CHROMA_PERSIST_DIR"],
        collection_name=current_app.config["CHROMA_COLLECTION_NAME"],
        top_k=min(top_k, chunk_count),
    )

    return jsonify(
        {
            "document_id": document_id,
            "question": question.strip(),
            "top_k": min(top_k, chunk_count),
            "results": results,
        }
    ), 200


@document_bp.route("/api/documents/<document_id>", methods=["DELETE"])
def delete_document(document_id: str):
    """Delete a document's PDF file and its ChromaDB chunks."""
    if not is_valid_document_id(document_id):
        return jsonify({"error": "Validation error", "message": "Invalid document_id format."}), 400

    deleted_chunks = delete_document_chunks(
        persist_dir=current_app.config["CHROMA_PERSIST_DIR"],
        collection_name=current_app.config["CHROMA_COLLECTION_NAME"],
        document_id=document_id,
    )

    pdf_path = os.path.join(current_app.config["UPLOAD_FOLDER"], f"{document_id}.pdf")
    file_deleted = False
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
        file_deleted = True

    if deleted_chunks == 0 and not file_deleted:
        return jsonify({"error": "Not found", "message": "Document not found."}), 404

    return jsonify(
        {
            "message": "Document deleted successfully.",
            "document_id": document_id,
            "deleted_chunks": deleted_chunks,
            "file_deleted": file_deleted,
        }
    ), 200
