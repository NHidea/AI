from typing import List

from . import db


def upsert_todos_for_today(user_id: int, titles: List[str], summaries: List[str]):
    if not titles:
        return
    if len(summaries) != len(titles):
        summaries = (summaries + [""] * len(titles))[:len(titles)]

    with db.get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT COALESCE(MAX(order_index), 0) AS max_idx FROM todo_item WHERE user_id=%s AND period_date=CURDATE()",
            (user_id,)
        )
        max_idx = (cur.fetchone() or {}).get("max_idx", 0) or 0

        placeholders = ", ".join(["%s"] * len(titles))
        cur.execute(
            f"DELETE FROM todo_item WHERE user_id=%s AND period_date=CURDATE() AND title IN ({placeholders})",
            (user_id, *titles)
        )

        sql_insert = """
            INSERT INTO todo_item
              (created_at, updated_at, checked_at, is_checked, order_index, period_date, title, summary, user_id)
            VALUES (NOW(6), NOW(6), NULL, 0, %s, CURDATE(), %s, %s, %s)
        """
        for i, (title, summary) in enumerate(zip(titles, summaries), start=1):
            cur.execute(sql_insert, (max_idx + i, title, summary, user_id))
        conn.commit()
