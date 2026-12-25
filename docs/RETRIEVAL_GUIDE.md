# Retrieval Guide (Phase 7)

## Debug Endpoint
`POST /api/documents/<document_id>/retrieve`

Request:
```json
{
  "question": "How many annual leaves do employees get?",
  "top_k": 3
}
```

Response:
```json
{
  "document_id": "...",
  "question": "How many annual leaves do employees get?",
  "top_k": 3,
  "results": [
    {
      "chunk_id": "..._p1_c0",
      "document_id": "...",
      "page_number": 1,
      "text": "Full-time employees receive 24 days of paid annual leave...",
      "distance": 0.2841
    }
  ]
}
```

## Why This Endpoint Matters
Testing retrieval *before* integrating the LLM lets you isolate the first half of RAG:
- If the right page is in `results` with a low distance → retrieval is healthy!
- If the right page is missing → fix chunking, embedding model, or `top_k` *before* blaming the LLM.
