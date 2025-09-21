# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.embeddings import load_index_and_model
from app.routes.health import router as health_router
from app.routes.recommend import router as recommend_router

app = FastAPI(title=config.APP_TITLE, version=config.APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우트 등록
app.include_router(health_router)
app.include_router(recommend_router)


@app.on_event("startup")
def on_startup():
    load_index_and_model()
