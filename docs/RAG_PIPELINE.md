# RAG Pipeline & LLM Integration (Phase 8)

## End-to-End Request Flow (`POST /api/chat/ask`)
1. Validate `document_id` (32-char hex UUID) and non-empty `question`.
2. Confirm `document_id` has indexed chunks in ChromaDB (`404` otherwise).
3. Embed `question` with the **same** Sentence Transformers model used during ingestion.
4. Retrieve `top_k` closest chunks filtered by `document_id`.
5. Apply relevance filter (`distance <= MAX_RELEVANCE_DISTANCE`).
   - If zero chunks pass, immediately return `NOT_FOUND_MESSAGE` with `sources: []` (saves an LLM call and prevents hallucination).
6. Build grounded prompt (`build_grounded_prompt()`).
7. Call OpenAI-compatible LLM API with `temperature=0.0` and an explicit timeout.
8. Construct `sources` directly from retrieved chunk metadata (`page_number`, `chunk_id`) — never trusting the LLM to invent page numbers.

## Prompt Anatomy
- **System prompt:** Enforces strict grounding, passive data treatment (prompt injection defense), exact not-found fallback, and no invented facts/page numbers.
- **User message:**
  - `<context>` block containing labeled excerpts (`[Page N | chunk_id]`)
  - `Question:` line containing the user's question

## Limitations to Remember
- **Relevance thresholds are imperfect:** A fixed cosine distance threshold (e.g., `0.75`) may occasionally reject a valid paraphrase or accept a topically similar chunk that doesn't actually answer the question.
- **LLM grounding isn't 100% guarantee:** Even at `temperature=0.0`, LLMs can occasionally misread a table or infer beyond the text — which is why we expose `retrieved_context` during development and verify answers against sources.
- **Secrets safety:** `LLM_API_KEY` lives only in `.env`, is never returned in responses, and is never logged.
