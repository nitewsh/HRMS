import ollama
import numpy as np
import hashlib
import threading

# =========================================================
# CONFIG
# =========================================================

EMBED_MODEL = "nomic-embed-text"
MAX_TEXT_LENGTH = 4000  # prevent overload
_embedding_cache = {}
_cache_lock = threading.Lock()


# =========================================================
# TEXT PREPROCESSING
# =========================================================

def preprocess_text(text: str) -> str:
    """
    Clean and truncate text for stable embedding.
    """
    if not text:
        return ""

    cleaned = text.replace("\n", " ").strip()
    return cleaned[:MAX_TEXT_LENGTH]


# =========================================================
# VECTOR NORMALIZATION
# =========================================================

def normalize_vector(vec: np.ndarray) -> np.ndarray:
    """
    Normalize vector for cosine similarity stability.
    """
    norm = np.linalg.norm(vec)
    if norm == 0:
        return vec
    return vec / norm


# =========================================================
# SINGLE EMBEDDING WITH CACHE
# =========================================================

def embed(text: str) -> np.ndarray:
    """
    Generate embedding for a single text with caching.
    """

    processed_text = preprocess_text(text)

    if not processed_text:
        return np.zeros(768)

    # Hash for caching
    text_hash = hashlib.md5(processed_text.encode()).hexdigest()

    with _cache_lock:
        if text_hash in _embedding_cache:
            return _embedding_cache[text_hash]

    try:
        response = ollama.embeddings(
            model=EMBED_MODEL,
            prompt=processed_text
        )

        vector = np.array(response.get("embedding", []), dtype=np.float32)

        if vector.size == 0:
            raise ValueError("Empty embedding")

        vector = normalize_vector(vector)

        with _cache_lock:
            _embedding_cache[text_hash] = vector

        return vector

    except Exception:
        # Fail-safe return zero vector
        return np.zeros(768)


# =========================================================
# BATCH EMBEDDING
# =========================================================

def embed_batch(texts: list) -> list:
    """
    Generate embeddings for multiple texts.
    """
    vectors = []
    for text in texts:
        vectors.append(embed(text))
    return vectors


# =========================================================
# COSINE SIMILARITY
# =========================================================

def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Compute cosine similarity between two normalized vectors.
    """
    if vec1.size == 0 or vec2.size == 0:
        return 0.0

    return float(np.dot(vec1, vec2))
