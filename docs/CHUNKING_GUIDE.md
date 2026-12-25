# Chunking Guide (Phase 5)

This guide explains the manual character-based chunking implemented in `backend/services/chunking_service.py`.

## Why We Chunk Documents
1. **Embedding focus:** A single vector for a 50-page PDF blends dozens of unrelated topics together. Small chunks keep each vector focused on one idea.
2. **Context window & cost:** Sending only the top-k relevant chunks is far faster and cheaper than sending an entire PDF to the LLM on every question.
3. **Accurate citations:** Each chunk carries its exact `page_number`.

## Numerical Example
Suppose `text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"` (26 characters), `chunk_size = 10`, `chunk_overlap = 3`:

- `step = chunk_size - chunk_overlap = 10 - 3 = 7`
- Chunk 0: `text[0:10]` → `"ABCDEFGHIJ"`
- Chunk 1: `text[7:17]` → `"HIJKLMNOPQ"` *(repeats `"HIJ"`)*
- Chunk 2: `text[14:24]` → `"OPQRSTUVWX"` *(repeats `"OPQ"`)*
- Chunk 3: `text[21:26]` → `"VWXYZ"` *(repeats `"VWX"`, stops because `end >= len(text)`)*

## Validation Rules
- `chunk_size` must be an integer `> 0`.
- `chunk_overlap` must be an integer `>= 0`.
- `chunk_overlap` must be **strictly less than** `chunk_size` (otherwise `step <= 0` would cause an infinite loop).

## Trade-offs
| Setting | Pros | Cons |
| --- | --- | --- |
| **Smaller chunks** (e.g., 200 chars) | Very precise vector match | May lose surrounding context |
| **Larger chunks** (e.g., 1000 chars) | More surrounding context | Diluted vector meaning; more tokens sent to LLM |
| **Higher overlap** | Less risk of cutting sentences | More duplicate text & larger vector DB |

## Character Count vs. Token Count
- **Characters** are exact letters/spaces/punctuation (easy to reason about and implement from scratch).
- **Tokens** are subword pieces used by LLMs and embedding models (roughly 1 token ≈ 4 characters in English).
- Character-based chunking is great for learning; production systems often switch to token-based or sentence/paragraph-aware chunking.

## Running Unit Tests
```powershell
cd "c:\Users\goswa\OneDrive\Desktop\Small AI projects\ai-pdf-chatbot\backend"
pytest -v
```
