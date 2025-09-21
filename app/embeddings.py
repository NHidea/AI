# app/embeddings.py
import os
import pickle
from typing import Any, Dict, List, Optional, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from . import config

INDEX: Optional[faiss.Index] = None
METAS: Optional[List[Dict[str, Any]]] = None
EMBEDDER: Optional[SentenceTransformer] = None


def load_index_and_model() -> Tuple[Optional[faiss.Index], Optional[List[Dict[str, Any]]], SentenceTransformer]:
    """환경변수 경로의 인덱스/메타와 임베더를 전역으로 로드."""
    global INDEX, METAS, EMBEDDER

    if EMBEDDER is None:
        EMBEDDER = SentenceTransformer(config.EMBED_MODEL)

    if os.path.exists(config.INDEX_PATH) and os.path.exists(config.METAS_PATH):
        INDEX = faiss.read_index(config.INDEX_PATH)
        with open(config.METAS_PATH, "rb") as f:
            METAS = pickle.load(f)
    else:
        INDEX, METAS = None, None

    return INDEX, METAS, EMBEDDER


def has_index() -> bool:
    return INDEX is not None and METAS is not None and EMBEDDER is not None


def require_index():
    if not has_index():
        raise RuntimeError("FAISS 인덱스가 없습니다. 먼저 ingest.py 를 실행하세요.")


def encode(texts: List[str]) -> np.ndarray:
    assert EMBEDDER is not None, "EMBEDDER not loaded"
    v = EMBEDDER.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    return v.astype("float32")


def cosine_search(query: str, top_k: int = 4) -> List[str]:
    require_index()
    q = encode([query])
    D, I = INDEX.search(q, top_k)
    ids = I[0].tolist()
    return [METAS[i]["text"] for i in ids if i >= 0]
