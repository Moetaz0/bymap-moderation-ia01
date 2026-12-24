FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_ENV=production \
    ARTIFACTS_DIR=/app/artifacts \
    DATA_DIR=/app/data

WORKDIR /app

# System dependencies for OCR (Arabic/French/English) and Pillow image I/O
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-ara \
    tesseract-ocr-fra \
    tesseract-ocr-eng \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first for layer caching
COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install .

# Copy application, evaluation scripts, and data/assets
COPY app ./app
COPY eval ./eval
COPY data ./data
COPY docs ./docs

# Create non-root user and ensure artifacts directory is writable
RUN useradd -m -u 10001 appuser && mkdir -p /app/artifacts && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]