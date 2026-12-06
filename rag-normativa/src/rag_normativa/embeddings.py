"""Cliente de embeddings de oMLX (API compatible con OpenAI)."""

from __future__ import annotations

import sys

import numpy as np
import requests

from .config import EMBEDDING_MODEL, OMLX_URL, omlx_headers

BATCH_SIZE = 32


def embed(texts: list[str], model: str = EMBEDDING_MODEL, progress: bool = False) -> np.ndarray:
    """Devuelve una matriz de vectores normalizados (norma L2 = 1)."""
    vectors: list[list[float]] = []
    for start in range(0, len(texts), BATCH_SIZE):
        response = requests.post(
            f"{OMLX_URL}/v1/embeddings",
            json={"model": model, "input": texts[start : start + BATCH_SIZE]},
            headers=omlx_headers(),
            timeout=600,
        )
        response.raise_for_status()
        data = sorted(response.json()["data"], key=lambda item: item["index"])
        vectors.extend(item["embedding"] for item in data)
        if progress:
            print(f"  embeddings: {len(vectors)}/{len(texts)}", file=sys.stderr, flush=True)
    matrix = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / np.clip(norms, 1e-12, None)
