FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGENTOPS_FACTORY_WORKSPACE_DIR=/app/workspaces \
    AGENTOPS_FACTORY_REPORTS_DIR=/app/reports

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY evals ./evals
COPY tests ./tests
COPY reports ./reports

RUN pip install --no-cache-dir . && mkdir -p /app/workspaces /app/reports

VOLUME ["/app/workspaces", "/app/reports"]
EXPOSE 8000

CMD ["uvicorn", "agentops_factory.api:app", "--host", "0.0.0.0", "--port", "8000"]
