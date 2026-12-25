import numpy as np
from sentence_transformers import SentenceTransformer

# Cache loaded models in memory so we do not reload weights on every call
_MODEL_CACHE: dict[str, SentenceTransformer] = {}


def get_embedding_model(model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    """Load and cache a local Sentence Transformers model."""
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = SentenceTransformer(model_name)
    return _MODEL_CACHE[model_name]


def generate_embedding(text: str, model_name: str = "all-MiniLM-L6-v2") -> list[float]:
    """
    Convert a single piece of text into a dense numeric vector (embedding).

    Input:
        text: non-empty string to embed.
        model_name: Sentence Transformers model identifier.

    Output:
        List of floats (e.g., 384 floats for 'all-MiniLM-L6-v2').
    """
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Cannot generate an embedding for empty text.")

    model = get_embedding_model(model_name)
    vector = model.encode(cleaned, convert_to_numpy=True)
    return vector.tolist()


def generate_embeddings(
    texts: list[str],
    model_name: str = "all-MiniLM-L6-v2",
) -> list[list[float]]:
    """
    Convert a batch of texts into embeddings in a single model call.

    Batch encoding is much faster than calling generate_embedding() in a loop.
    """
    if not texts:
        return []

    cleaned_texts = [text.strip() for text in texts]
    if any(not text for text in cleaned_texts):
        raise ValueError("Cannot generate embeddings when a text item is empty.")

    model = get_embedding_model(model_name)
    vectors = model.encode(cleaned_texts, convert_to_numpy=True)
    return vectors.tolist()


def cosine_similarity(
    vec_a: list[float] | np.ndarray,
    vec_b: list[float] | np.ndarray,
) -> float:
    """
    Compute cosine similarity between two vectors using NumPy.

    Formula:
        cos(theta) = (a · b) / (||a|| * ||b||)

    Range:
        +1.0 -> pointing in the exact same direction (very similar meaning)
         0.0 -> perpendicular / unrelated
        -1.0 -> opposite direction
    """
    a = np.asarray(vec_a, dtype=np.float64)
    b = np.asarray(vec_b, dtype=np.float64)

    if a.shape != b.shape:
        raise ValueError(f"Vector dimensions must match: got {a.shape} and {b.shape}.")

    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0.0 or norm_b == 0.0:
        raise ValueError("Cosine similarity is undefined for a zero-length vector.")

    return float(np.dot(a, b) / (norm_a * norm_b))
