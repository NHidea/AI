# app/routes/health.py
from fastapi import APIRouter

from app import config
from app.embeddings import has_index

router = APIRouter(prefix="", tags=["health"])


@router.get("/health")
def health():
    return {
        "ok": True,
        "index": bool(has_index()),
        "db": {"host": config.DB_HOST, "name": config.DB_NAME},
    }
