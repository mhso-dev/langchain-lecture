FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    "fastapi>=0.165.2" \
    "uvicorn[standard]>=0.56.0" \
    "psycopg[binary]>=3.3.9" \
    "psycopg-pool>=3.3.3" \
    "pydantic>=2.14.4" \
    "langchain>=1.5.2" \
    "langchain-openai>=1.8.7" \
    "langgraph>=1.2.25" \
    "mcp>=2.3.0"

COPY src /app/src
ENV PYTHONPATH=/app/src

EXPOSE 8000
CMD ["uvicorn", "daypilot.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
