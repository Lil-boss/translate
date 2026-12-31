FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim
WORKDIR /app
# venv lives outside /app so the dev bind mount doesn't hide it
ENV UV_PROJECT_ENVIRONMENT=/venv UV_LINK_MODE=copy PATH=/venv/bin:$PATH
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY . .
USER nobody
CMD ["uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8001"]
