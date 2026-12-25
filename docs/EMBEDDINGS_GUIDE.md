# Embeddings Guide (Phase 6)

This guide explains how `backend/services/embedding_service.py` converts text into numeric vectors and measures semantic similarity.

## Model Choice
- Default model: `all-MiniLM-L6-v2` (configured via `EMBEDDING_MODEL` in `.env`).
- Output dimensions: **384 floats** per text input.
- Runs **locally** (no API key or per-token cost).
- First run downloads the model weights once and caches them locally.

## Why We Cache the Model (`_MODEL_CACHE`)
Loading neural network weights from disk takes a couple of seconds and uses memory. Caching the `SentenceTransformer` instance by `model_name` means subsequent calls in the same process are instant.

## Single vs. Batch Embedding
- `generate_embedding(text)` encodes one string (great for a user's question).
- `generate_embeddings(texts)` encodes a list of strings in one batched call (much faster when ingesting dozens of PDF chunks because PyTorch/CPU vectorizes the work).

## Cosine Similarity Formula
$$\text{cosine\_similarity}(a, b) = \frac{a \cdot b}{\|a\| \times \|b\|}$$

- **Dot product (`a · b`)**: multiplies matching positions and sums them up (`np.dot(a, b)`).
- **Norm (`||a||`)**: length (magnitude) of the vector (`np.linalg.norm(a)`).
- Dividing by the lengths ignores vector size and measures only the **angle** between the two vectors:
  - `1.0` = same direction (very similar meaning)
  - `0.0` = unrelated
  - `-1.0` = opposite direction

## Demo Script
Run `python demo_embeddings.py` inside `backend/` to compare:
1. `"How many leaves do employees get?"`
2. `"What is the annual vacation allowance?"`
3. `"What is the company cafeteria timing?"`

Expected pattern:
- S1 vs S2 scores **much higher** than S1 vs S3 or S2 vs S3, even though S1 and S2 share almost no exact words.
