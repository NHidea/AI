from typing import Any, Dict, List, Optional
import pandas as pd


def build_insight(mbti: Optional[str], logs: List[Dict]) -> str:
    df = pd.DataFrame(logs) if logs else pd.DataFrame(columns=["amount", "content", "transaction_at"])
    total = float(df["amount"].sum()) if not df.empty else 0.0
    cnt = len(df)
    top_words = []
    if not df.empty:
        words = " ".join(df["content"].fillna("")).split()
        if words:
            s = pd.Series(words).value_counts()
            top_words = s.head(5).index.tolist()
    return f"최근 {cnt}건, 총 지출 {int(total):,}원. 주요 키워드: {', '.join(top_words) if top_words else '없음'}. MBTI: {mbti or '미확인'}"


def default_todo_rules(mbti: Optional[str], logs: List[Dict]) -> List[str]:
    high_spend = any((l.get("amount") or 0) >= 50000 for l in logs)
    todos = []
    todos.append("지출 큰 건 1건 선택해 필요성 태깅" if high_spend else "오늘 지출 1건 기록하기")
    todos.append("이번 주 예산 점검 5분" if mbti and mbti.endswith("J") else "이번 주 하고 싶은 소비 1가지 메모")
    todos.append("하루 5천원 절약 아이디어 실행")
    return todos[:3]


def summaries_for_titles(titles: List[str], insight: str) -> List[str]:
    rules = {
        "오늘 지출 1건 기록하기": "당일 결제 1건 가계부 입력",
        "이번 주 예산 점검 5분": "이번 주 지출/예산 차이 확인",
        "이번 주 하고 싶은 소비 1가지 메모": "하고 싶은 소비 1개 구체화",
        "지출 큰 건 1건 선택해 필요성 태깅": "큰 지출 1건에 카테고리/메모 추가",
        "하루 5천원 절약 아이디어 실행": "작은 절약 1가지 즉시 실천",
    }
    return [rules.get(t, f"{t} 실행 포인트 기록") for t in titles]
