FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.12 /uv /uvx /bin/

# 의존성 명세와 uv.lock을 먼저 복사하고 --locked로 둘의 정합성을 확인한 뒤 설치해, 재현 가능한 설치와 레이어 캐시를 함께 얻습니다.
COPY pyproject.toml uv.lock README.md ./
COPY src/ ./src/
RUN uv sync --locked --no-dev
ENV PATH="/app/.venv/bin:$PATH"

# 애플리케이션 코드 복사 및 비루트(non-root) 실행 사용자 전환
COPY apps/unit-09/ ./apps/unit-09/
COPY data/ ./data/
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

CMD ["uvicorn", "care_agent_api:app", "--app-dir", "/app/apps/unit-09", "--host", "0.0.0.0", "--port", "8000"]
