# Project 4: AI PDF Chatbot — Learn RAG From Scratch

A minimal, framework-free RAG (Retrieval-Augmented Generation) application built with Flask, PyMuPDF, Sentence Transformers, NumPy, ChromaDB, an OpenAI-compatible LLM API, and Next.js.

No LangChain or LlamaIndex — every step of the pipeline is explicit and readable.

## Ports
- **Backend (Flask):** `http://127.0.0.1:5003`
- **Frontend (Next.js):** `http://localhost:3003`

## Quick Start

### 1. Backend
```powershell
cd "c:\Users\goswa\OneDrive\Desktop\Small AI projects\ai-pdf-chatbot\backend"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### 2. Frontend
```powershell
cd "c:\Users\goswa\OneDrive\Desktop\Small AI projects\ai-pdf-chatbot\frontend"
npm install
npm run dev
```

### 3. Unit Tests
```powershell
cd "c:\Users\goswa\OneDrive\Desktop\Small AI projects\ai-pdf-chatbot\backend"
pytest -v
```

### 4. Embeddings Demo (Phase 6)
```powershell
cd "c:\Users\goswa\OneDrive\Desktop\Small AI projects\ai-pdf-chatbot\backend"
python demo_embeddings.py
```

## API Endpoints
| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Health check |
| `POST` | `/api/documents/upload` | Validate, extract, chunk, embed, and store PDF in ChromaDB |
| `GET` | `/api/documents/<document_id>` | Inspect extracted pages and chunk count |
| `POST` | `/api/documents/<document_id>/retrieve` | Debug retrieval: top-k chunks and cosine distances (no LLM) |
| `POST` | `/api/chat/ask` | Full RAG pipeline: retrieve, ground prompt, call LLM, cite pages |
| `DELETE` | `/api/documents/<document_id>` | Remove PDF file and its chunks from ChromaDB |

## Documentation
- [FLASK_CONCEPTS.md](docs/FLASK_CONCEPTS.md)
- [PDF_PROCESSING.md](docs/PDF_PROCESSING.md)
- [CHUNKING_GUIDE.md](docs/CHUNKING_GUIDE.md)
- [EMBEDDINGS_GUIDE.md](docs/EMBEDDINGS_GUIDE.md)
- [VECTOR_DATABASE.md](docs/VECTOR_DATABASE.md)
- [RETRIEVAL_GUIDE.md](docs/RETRIEVAL_GUIDE.md)
- [RAG_PIPELINE.md](docs/RAG_PIPELINE.md)
- [NEXTJS_CONCEPTS.md](docs/NEXTJS_CONCEPTS.md)
- [TESTING.md](docs/TESTING.md)
- [DEBUGGING.md](docs/DEBUGGING.md)
