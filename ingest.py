"""
kb/ 폴더의 *.txt 를 읽어 임베딩 후 FAISS 인덱스와 메타를 생성.
사용: python ingest.py
"""
import glob
import os
import pickle
from typing import Any, Dict, List

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app import config


def read_kb() -> List[Dict[str, Any]]:
    metas: List[Dict[str, Any]] = []
    # 모든 KB 텍스트는 UTF-8(BOM 없음)로 저장해 주세요.
    for path in glob.glob("kb/*.txt"):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        if not text:
            continue
        # 빈 줄 기준 문단 분리 (양쪽 공백 제거)
        paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
        for chunk in paragraphs:
            metas.append({"text": chunk, "source": os.path.basename(path)})
    return metas


def main():
    print("Loading model:", config.EMBED_MODEL)
    model = SentenceTransformer(config.EMBED_MODEL)

    print("Reading KB...")
    metas = read_kb()
    texts = [m["text"] for m in metas]
    print(f"Texts: {len(texts)}")

    if not texts:
        raise SystemExit("KB가 비어있습니다. kb/*.txt를 확인하세요.")

    print("Encoding...")
    vecs = model.encode(
        texts, normalize_embeddings=True, convert_to_numpy=True
    ).astype("float32")

    dim = int(vecs.shape[1])
    index = faiss.IndexFlatIP(dim)
    index.add(vecs)

    print("Saving index...")
    faiss.write_index(index, config.INDEX_PATH)
    with open(config.METAS_PATH, "wb") as f:
        pickle.dump(metas, f)

    print("Done. ->", config.INDEX_PATH, config.METAS_PATH)


if __name__ == "__main__":
    main()
