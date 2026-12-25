# PDF Processing Guide (Phase 3)

This guide tracks the actual PDF handling logic in `ai-pdf-chatbot/backend/`.

## Phase 3: Upload & Validation

### Endpoint
- `POST /api/documents/upload`
- Content type: `multipart/form-data`
- Form field key: `file`

### Validation Pipeline (`services/pdf_service.py`)
1. **Field presence** (`routes/document_routes.py`): Checks `"file" in request.files`. Missing → `400 Bad Request`.
2. **Filename present**: Rejects empty filenames (`""`). Missing → `400`.
3. **Sanitization**: Uses `werkzeug.utils.secure_filename` to strip dangerous path characters (e.g., `../../secret.pdf`).
4. **Extension check**: Only `.pdf` (case-insensitive) is allowed. Otherwise → `400`.
5. **Size check**:
   - Flask automatically rejects requests larger than `Config.MAX_CONTENT_LENGTH` with `413 Payload Too Large`.
   - `validate_pdf_upload()` also rejects `0`-byte empty files with `400`.
6. **Magic bytes check**: Reads the first 5 bytes of the file stream and requires `b"%PDF-"`. A renamed `.txt` file fails here → `400`.
7. **Storage**: Saves valid files to `backend/uploads/<document_id>.pdf` using a generated UUID so user filenames never collide or overwrite each other.

### Temporary vs. Permanent Storage
Right now the uploaded PDF is saved to `backend/uploads/<document_id>.pdf` so Phase 4 can open it with PyMuPDF. Later, once text is extracted and chunk embeddings are stored in ChromaDB, you can choose whether to keep the original PDF (e.g., for downloads/re-processing) or delete it immediately after ingestion to save disk space.

### Common Errors & Debugging
- **400 `Missing file field`**: In Postman, ensure Body is `form-data`, key is `file`, and the dropdown type is `File` (not `Text`).
- **400 `Invalid or corrupted PDF file`**: The file extension was `.pdf`, but its first 5 bytes are not `%PDF-`.
- **413 `File too large`**: Increase `MAX_UPLOAD_SIZE_MB` in `backend/.env` or upload a smaller PDF.

## Phase 4: Page-by-Page Text Extraction (PyMuPDF)

### Dependencies Added
- `PyMuPDF>=1.24.0,<2.0.0` (imported as `pymupdf`; legacy alias is `fitz`).

### Function: `extract_text_from_pdf(pdf_path, document_id)`
- Opens the PDF with `pymupdf.open(pdf_path)` inside a `with doc:` context manager so the file handle is always closed.
- Iterates through pages using `enumerate(doc)` and converts 0-based index to 1-based `page_number`.
- Calls `page.get_text("text")` and `.strip()`.
- Tracks any blank/image-only pages in `empty_pages`.
- Raises `PDFExtractionError` if the PDF is corrupted, has 0 pages, or has no extractable text at all (scanned PDF).

### Output Shape
```json
{
  "document_id": "9f8c2a...",
  "total_pages": 2,
  "empty_pages": [],
  "pages": [
    { "page_number": 1, "text": "Employee leave policy..." },
    { "page_number": 2, "text": "Remote work policy..." }
  ]
}
```

### Why Page Metadata Matters
Without `page_number` attached to every page's text, our RAG chatbot could never tell the user *where* an answer came from (source citations).

### Scanned PDFs & OCR
Scanned PDFs store page content as raster images (pixels), not text objects. PyMuPDF extracts embedded text objects, so scanned pages return empty strings `""`. Fixing that requires OCR (e.g., Tesseract), which is intentionally outside the initial scope.
