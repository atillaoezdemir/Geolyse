FROM python:3.12-slim

WORKDIR /app

ENV PYTHONPATH=/app

RUN apt-get update && apt-get install -y gcc libpq-dev

COPY pyproject.toml poetry.lock ./

RUN pip install poetry \
    && poetry config virtualenvs.create false \
    && poetry install --no-root

COPY . .

CMD ["sh", "-c", "alembic upgrade head && uvicorn services.api.src.main:app --host 0.0.0.0 --port 8000"]