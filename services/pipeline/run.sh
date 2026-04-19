#!/bin/bash

set -e

echo "Starting Pipeline Service..."

if [ -f ".env" ]; then
  set -a
  source .env
  set +a
else
  echo ".env file not found!"
  exit 1
fi

echo "Installing dependencies..."
poetry install

echo "Starting server..."
poetry run uvicorn main:app \
  --reload \
  --host 0.0.0.0 \
  --port ${PORT:-8000} \
  --app-dir src