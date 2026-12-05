FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    "fastapi>=0.115.0" \
    "uvicorn[standard]>=0.32.0" \
    "psycopg[binary]>=3.2.0" \
    "psycopg-pool>=3.2.0" \
    "pydantic>=2.10.0" \
    "langchain>=1.5.0" \
    "langchain-openai>=0.3.0" \
    "langgraph>=1.0.0" \
    "mcp>=1.2.0"

COPY src /app/src
ENV PYTHONPATH=/app/src

EXPOSE 8000
CMD ["uvicorn", "daypilot.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
