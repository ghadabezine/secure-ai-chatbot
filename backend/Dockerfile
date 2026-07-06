FROM python:3.11-slim

WORKDIR /app

# System deps needed by some Python packages (chromadb, sentence-transformers)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps first (better layer caching)
COPY requirements.txt .
COPY backend/requirements-db.txt ./requirements-db.txt
RUN pip install --no-cache-dir -r requirements.txt -r requirements-db.txt

# Pre-download the embedding model INTO the image so it's cached at build time,
# not re-downloaded every container start
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]