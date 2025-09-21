import pymysql
from . import config

def get_conn():
    # charset을 utf8mb4로 지정
    conn = pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASS,
        database=config.DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,  # 트랜잭션 필요 없으면 편의상
    )
    # 세션 레벨도 확실히 고정
    with conn.cursor() as cur:
        cur.execute("SET NAMES utf8mb4 COLLATE utf8mb4_general_ci")
        # (선택) 한국 시간대 고정
        # cur.execute("SET time_zone = '+09:00'")
    return conn
