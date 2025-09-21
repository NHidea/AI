import os

# ---------- 서버 ----------
APP_TITLE = os.getenv("APP_TITLE", "Fintech RAG Todo Recommender")
APP_VERSION = os.getenv("APP_VERSION", "0.4.0")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

# ---------- DB ----------
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "fintech")

# ---------- RAG / 임베딩 ----------
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
INDEX_PATH = os.getenv("INDEX_PATH", "faiss.index")
METAS_PATH = os.getenv("METAS_PATH", "metas.pkl")

# ---------- CORS ----------
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]
