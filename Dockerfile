FROM python:3.12-slim

WORKDIR /app

ENV PYTHONPATH=/app
ENV PDFIUM_LIB_PATH=/opt/pdfium/libpdfium.so
ENV ORT_DYLIB_PATH=/opt/onnxruntime/lib/libonnxruntime.so
ENV PDF_INSPECTOR_MODEL_CACHE=/var/cache/pdf-inspector

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    gcc \
    libpq-dev \
    libglib2.0-0 \
    libcairo2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-2.0-0 \
    && rm -rf /var/lib/apt/lists/*

ARG TARGETARCH
RUN case "${TARGETARCH}" in \
        amd64) pdfium_asset=firecrawl-pdfium-linux-x64.tgz; ort_asset=onnxruntime-linux-x64-1.27.0.tgz ;; \
        arm64) pdfium_asset=firecrawl-pdfium-linux-arm64.tgz; ort_asset=onnxruntime-linux-aarch64-1.27.0.tgz ;; \
        *) echo "Unsupported OCR architecture: ${TARGETARCH}" >&2; exit 1 ;; \
    esac \
    && mkdir -p /opt/pdfium /opt/onnxruntime /var/cache/pdf-inspector \
    && curl --fail --location --retry 3 \
        "https://github.com/firecrawl/pdfium-rs/releases/download/native-v7988/${pdfium_asset}" \
        --output /tmp/pdfium.tgz \
    && tar -xzf /tmp/pdfium.tgz --strip-components=1 -C /opt/pdfium \
    && curl --fail --location --retry 3 \
        "https://github.com/microsoft/onnxruntime/releases/download/v1.27.0/${ort_asset}" \
        --output /tmp/onnxruntime.tgz \
    && tar -xzf /tmp/onnxruntime.tgz --strip-components=1 -C /opt/onnxruntime \
    && rm /tmp/pdfium.tgz /tmp/onnxruntime.tgz

ENV POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1 \
    PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml poetry.lock ./

RUN pip install --no-cache-dir poetry \
    && poetry install --no-root \
    && echo 'export PATH="/app/.venv/bin:$PATH"' >> /etc/profile

COPY . .

CMD ["uvicorn", "services.api.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
