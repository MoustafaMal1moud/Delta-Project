# ==============================================================================
# Delta Project - Production-Ready Dockerfile
# ==============================================================================
# Multi-stage build for optimized image size and security
# Features: Non-root user, health checks, PyTorch support, minimal attack surface
# ==============================================================================

# ==============================================================================
# Stage 1: Builder - Install dependencies
# ==============================================================================
FROM python:3.12-slim AS builder

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Set up Python environment
WORKDIR /app
COPY requirements.txt .

# Install Python dependencies in stages to prevent memory exhaustion
# 1. Core build tools
RUN pip install --no-cache-dir setuptools wheel

# 2. PyTorch (CPU version for smaller image)
RUN pip install --no-cache-dir --prefix=/install torch --index-url https://download.pytorch.org/whl/cpu

# 3. Heavy ML dependencies
RUN pip install --no-cache-dir --prefix=/install numpy>=1.26.4 pandas>=2.1.4 scikit-learn>=1.3.2

# 4. Remaining dependencies
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ==============================================================================
# Stage 2: Runtime - Production image
# ==============================================================================
FROM python:3.12-slim

# Metadata labels
LABEL maintainer="Delta Project Team"
LABEL version="1.0.0"
LABEL description="Delta Project - AI-Driven Self-Healing Network Framework with SRA"

# Install only runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    iputils-ping \
    curl \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN groupadd -r delta && useradd -r -g delta delta

# Set working directory
WORKDIR /app

# Copy Python dependencies from builder
COPY --from=builder /install /usr/local

# Copy application code
COPY --chown=delta:delta src/ src/
COPY --chown=delta:delta ml/ ml/
COPY --chown=delta:delta examples/ examples/
COPY --chown=delta:delta tests/ tests/

# Create necessary directories
RUN mkdir -p logs src/models && chown -R delta:delta logs src/models

# Set environment variables
ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV LOKY_MAX_CPU_COUNT=4

# Switch to non-root user
USER delta

# Expose ports
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Default entrypoint
ENTRYPOINT ["python", "src/main_server.py"]

# Usage examples:
# - docker run delta-project                              # Main server
# - docker run delta-project python src/train_models.py  # Train models
# - docker run delta-project python src/ai_node.py --id 1 --port 5001  # AI node
