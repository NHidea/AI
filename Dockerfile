FROM python:3.11-slim

WORKDIR /app

# 시스템 deps (faiss, sentence-transformers가 사용하는 것들)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git wget curl ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 코드
COPY app ./app
COPY ingest.py .
# 인덱스/메타/KB는 컨테이너 빌드 시 포함하거나, 볼륨/마운트로 주입
# 필요하면 아래 주석 해제
# COPY kb ./kb
# COPY faiss.index metas.pkl ./

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
