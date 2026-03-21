FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY gpu_orchestration/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy server code
COPY gpu_orchestration /app/gpu_orchestration

# Create storage directory
RUN mkdir -p /app/storage

# Environment
ENV PORT=8000
ENV HOST=0.0.0.0
ENV QUEUE_STORAGE_DIR=/app/storage

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:${PORT}/health').raise_for_status()"

# Run server
CMD ["python", "-m", "gpu_orchestration.server.main"]
