# app/routes/recommend.py
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.embeddings import load_index_and_model, has_index
from app.recommender import build_insight, default_todo_rules, summaries_for_titles
from app.retriever import fetch_mbti_and_logs, build_query, retrieve_snippets
from app.generator import upsert_todos_for_today

router = APIRouter(prefix="", tags=["recommend"])


class RecommendResponse(BaseModel):
    userId: int
    mbti: Optional[str]
    retrievedSnippets: List[str]
    insight: str
    todos: List[str]


@router.post("/reload-index")
def reload_index():
    load_index_and_model()
    return {"reloaded": True, "index": bool(has_index())}


@router.get("/recommend-todos", response_model=RecommendResponse)
def recommend_todos(userId: int = Query(...), days: int = 30, top_k: int = 4):
    data = fetch_mbti_and_logs(userId, days=days)
    mbti, logs = data["mbti"], data["logs"]

    query = build_query(mbti, logs)
    snippets = retrieve_snippets(query, top_k=top_k)
    insight = build_insight(mbti, logs)
    todos = default_todo_rules(mbti, logs)  # (현재: 규칙 기반 생성)

    return RecommendResponse(
        userId=userId, mbti=mbti, retrievedSnippets=snippets, insight=insight, todos=todos
    )


@router.post("/recommend-and-save", response_model=RecommendResponse)
def recommend_and_save(userId: int = Query(...), days: int = 30, top_k: int = 4):
    data = fetch_mbti_and_logs(userId, days=days)
    mbti, logs = data["mbti"], data["logs"]

    query = build_query(mbti, logs)
    snippets = retrieve_snippets(query, top_k=top_k)
    insight = build_insight(mbti, logs)
    todos = default_todo_rules(mbti, logs)

    summaries = summaries_for_titles(todos, insight)
    try:
        upsert_todos_for_today(userId, todos, summaries)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Todo 저장 실패: {e}")

    return RecommendResponse(
        userId=userId, mbti=mbti, retrievedSnippets=snippets, insight=insight, todos=todos
    )
