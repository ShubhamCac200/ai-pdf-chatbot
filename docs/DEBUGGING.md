# Debugging Guide (Phase 10)

When your RAG chatbot returns a wrong or unexpected result, debug **one stage at a time** from top to bottom:

| Stage | How to Check | Common Root Cause |
| :--- | :--- | :--- |
| **1. Upload / Validation** | Check HTTP status (`400` / `413`) and response `message` | Wrong `form-data` key, fake PDF header, or file over size limit |
| **2. Text Extraction** | Call `GET /api/documents/<document_id>` | Scanned/image PDF, garbled PDF layout, or empty pages |
| **3. Chunking** | Run `pytest tests/test_chunking_service.py` or test `chunk_text()` directly | `chunk_size` too small (loses context) or too large (dilutes embeddings) |
| **4. Embeddings** | Run `python demo_embeddings.py` | Different models used during ingestion vs. query time |
| **5. ChromaDB** | Check `chunk_count` in `GET /api/documents/<document_id>` | Document wasn't indexed, or wrong `document_id` passed |
| **6. Retrieval** | Call `POST /api/documents/<document_id>/retrieve` | Right page not in `top_k`, or `MAX_RELEVANCE_DISTANCE` too strict |
| **7. LLM Generation** | Inspect `retrieved_context` in `/api/chat/ask` response | Right chunk *was* retrieved, but LLM misread it, timed out, or API key/model is invalid |
| **8. Frontend** | Open browser DevTools → Network & Console | CORS origin mismatch (`localhost:3003` vs `127.0.0.1:3003`) or Flask not running on `5003` |

## Rule of Thumb
- **Right chunk missing from `retrieved_context`?** → Fix **retrieval** (extraction, chunking, `top_k`, distance threshold).
- **Right chunk IS in `retrieved_context`, wrong answer?** → Fix **generation** (prompt wording, model choice, temperature).
