# Testing Guide & End-to-End Checklist (Phase 10)

## Automated Tests (Pytest)
Run from `ai-pdf-chatbot/backend/` with `venv` active:
```powershell
pytest -v
```

Included test suites:
- `tests/test_chunking_service.py` — sliding window, overlap, empty text, metadata preservation, invalid parameters.
- `tests/test_api_validation.py` — health check, 404/405 JSON errors, missing/non-PDF/empty/fake-header uploads, invalid IDs, empty questions.
- `tests/test_llm_service.py` — grounded prompt formatting, prompt-injection defense text, missing API key error.

## Manual End-to-End Checklist (Postman & Browser)
- [ ] `GET /api/health` returns `200 OK`.
- [ ] Valid PDF uploads (`201 Created`) and reports `total_pages > 0` and `total_chunks > 0`.
- [ ] Non-PDF `.txt` file returns `400`.
- [ ] Fake `.pdf` (renamed text file) returns `400`.
- [ ] Corrupted PDF (`%PDF-1.4 garbage`) returns `400` and is deleted from `uploads/`.
- [ ] Empty `0`-byte PDF returns `400`.
- [ ] File over `MAX_UPLOAD_SIZE_MB` returns `413`.
- [ ] Scanned/image-only PDF returns `400` with OCR-out-of-scope message.
- [ ] `GET /api/documents/<document_id>` returns extracted pages and `chunk_count`.
- [ ] `POST /api/documents/<document_id>/retrieve` returns relevant chunks with lower distances than unrelated questions.
- [ ] Uploading a second PDF keeps both isolated (`document_id` filtering).
- [ ] Relevant question to `POST /api/chat/ask` returns grounded answer + valid `sources`.
- [ ] Unrelated question to `POST /api/chat/ask` returns `"I could not find this information in the uploaded document."` with `sources: []`.
- [ ] `DELETE /api/documents/<document_id>` removes both the PDF file and ChromaDB chunks.
- [ ] Frontend on `http://localhost:3003` uploads a PDF, displays status, answers questions, shows page badges, and expands retrieved context.
