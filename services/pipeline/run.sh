#!/bin/bash

set -e

echo "Starting Pipeline Service..."

if [ ! -d "venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv venv
fi

source venv/bin/activate

pip install -r requirements.txt

if [ -f ".env" ]; then
  set -a
  source .env
  set +a
fi

if [ ! -f "venv/.installed" ]; then
  pip install -r requirements.txt
  touch venv/.installed
fi
export PYTHONPATH=$(pwd)/src

# run
uvicorn main:app --reload --host 0.0.0.0 --port 8000