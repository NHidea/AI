from typing import List

import pandas as pd

from . import db
from .embeddings import cosine_search


def fetch_mbti_and_logs(user_id: int, days: int = 30):
    sql_mbti_from_user = """
        SELECT u.user_id, u.character_id, c.mbti_code
        FROM user u
        LEFT JOIN mbti_character c ON u.character_id = c.character_id
        WHERE u.user_id=%s
    """
    sql_answers = "SELECT option_code FROM user_mbti_answer WHERE user_id=%s"
    sql_logs = """
        SELECT amount, content, transaction_at
        FROM consumption_log
        WHERE user_id=%s AND transaction_at >= (UTC_TIMESTAMP() - INTERVAL %s DAY)
        ORDER BY transaction_at DESC
    """
    with db.get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql_mbti_from_user, (user_id,))
        row = cur.fetchone()
        mbti_code = row["mbti_code"] if row and row["mbti_code"] else None

        if not mbti_code:
            cur.execute(sql_answers, (user_id,))
            ans = [r["option_code"] for r in cur.fetchall()]
            if ans:
                def pick(pos, neg): return pos if ans.count(pos) >= ans.count(neg) else neg
                mbti_code = "".join([pick("E", "I"), pick("S", "N"), pick("T", "F"), pick("J", "P")])

        cur.execute(sql_logs, (user_id, days))
        logs = cur.fetchall()
    return {"mbti": mbti_code, "logs": logs}


def build_query(mbti: str | None, logs: list[dict]) -> str:
    bits = [f"MBTI {mbti} 소비 성향"] if mbti else ["초보자 재무 습관"]
    if logs:
        avg = int(pd.DataFrame(logs)["amount"].mean())
        bits.append(f"최근 평균 지출 {avg}원 절약 팁")
    return " / ".join(bits)


def retrieve_snippets(query: str, top_k: int = 4) -> List[str]:
    try:
        return cosine_search(query, top_k=top_k)
    except Exception:
        return []
