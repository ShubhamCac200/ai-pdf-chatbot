"""
Phase 6 demonstration script: embeddings & cosine similarity with NumPy.

Run inside backend/ with your virtual environment active:
    python demo_embeddings.py
"""

from config import Config
from services.embedding_service import cosine_similarity, generate_embeddings


def main() -> None:
    sentences = [
        "How many leaves do employees get?",
        "What is the annual vacation allowance?",
        "What is the company cafeteria timing?",
    ]

    print(f"Loading model: {Config.EMBEDDING_MODEL}")
    embeddings = generate_embeddings(sentences, model_name=Config.EMBEDDING_MODEL)

    print(f"\nEmbedding dimension: {len(embeddings[0])} floats per sentence\n")

    for idx, (sentence, vector) in enumerate(zip(sentences, embeddings), start=1):
        preview = [round(value, 4) for value in vector[:8]]
        print(f"S{idx}: {sentence}")
        print(f"    vector preview (first 8 of {len(vector)}): {preview}\n")

    print("Pairwise Cosine Similarity:")
    print(f"  S1 vs S2 (leave vs vacation):    {cosine_similarity(embeddings[0], embeddings[1]):.4f}")
    print(f"  S1 vs S3 (leave vs cafeteria):   {cosine_similarity(embeddings[0], embeddings[2]):.4f}")
    print(f"  S2 vs S3 (vacation vs cafeteria):{cosine_similarity(embeddings[1], embeddings[2]):.4f}")


if __name__ == "__main__":
    main()
