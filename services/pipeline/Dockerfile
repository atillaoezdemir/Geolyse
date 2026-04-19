FROM python:3.12-slim

WORKDIR /app

COPY src ./src

RUN pip install fastapi uvicorn

ENV PYTHONPATH=/app/src

WORKDIR /app/src

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]