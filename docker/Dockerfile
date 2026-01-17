# ============================================================
# Churn Analytics as a Service (CaaS)
# API Container
# ============================================================

# Use a slim, stable Python base
FROM python:3.11-slim

# ------------------------------------------------------------
# Environment
# ------------------------------------------------------------
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# ------------------------------------------------------------
# System dependencies (minimal)
# ------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------
# Security: non-root user
# ------------------------------------------------------------
RUN useradd --create-home --shell /bin/bash appuser
WORKDIR /app
USER appuser

# ------------------------------------------------------------
# Python dependencies
# ------------------------------------------------------------
COPY docker/requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# ------------------------------------------------------------
# Application code
# ------------------------------------------------------------
COPY api /app/api

# ------------------------------------------------------------
# Runtime
# ------------------------------------------------------------
EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
