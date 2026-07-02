# ─────────────────────────────────────────────────────────────────────────────
# SPQR-IoMT Multi-stage Dockerfile
#
# Stages:
#   base  → Minimal Python 3.10 slim with system deps
#   dev   → base + Jupyter + testing tools
#   prod  → base + only runtime deps (no dev tools)
#
# Build:
#   docker build --target prod -t spqr-iomt:latest .
#   docker build --target dev  -t spqr-iomt:dev .
#
# Run:
#   docker run --rm -p 8000:8000 spqr-iomt:latest spqr api start
#   docker-compose up
# ─────────────────────────────────────────────────────────────────────────────

# ── Stage 1: base ────────────────────────────────────────────────────────────
FROM python:3.10-slim AS base

LABEL maintainer="SPQR-IoMT Research Team <research@spqr-iomt.dev>"
LABEL description="Secure & Privacy-Preserving Quantum-Resilient IoMT Platform"
LABEL version="1.0.0"

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    ninja-build \
    libssl-dev \
    libffi-dev \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash spqr
WORKDIR /app

# Copy dependency files first (Docker layer caching)
COPY requirements.txt pyproject.toml setup.py ./

# Install base Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir \
        numpy>=1.24.0 \
        scikit-learn>=1.3.0 \
        scipy>=1.11.0 \
        pandas>=2.0.0 \
        pyyaml>=6.0.1 \
        click>=8.1.0 \
        rich>=13.0.0 \
        tqdm>=4.65.0 \
        tabulate>=0.9.0 \
        cryptography>=41.0.0 \
        pycryptodome>=3.20.0 \
        matplotlib>=3.7.0 \
        seaborn>=0.12.0 \
        plotly>=5.15.0

# ── Stage 2: dev ─────────────────────────────────────────────────────────────
FROM base AS dev

# Install ML + Federated Learning stack
RUN pip install --no-cache-dir \
    torch>=2.0.0 \
    torchvision>=0.15.0 \
    opacus>=1.4.0 \
    flwr>=1.5.0

# Install API + dev tools
RUN pip install --no-cache-dir \
    fastapi>=0.104.0 \
    "uvicorn[standard]>=0.24.0" \
    httpx>=0.25.0 \
    pydantic>=2.0.0 \
    pytest>=7.4.0 \
    pytest-cov>=4.1.0 \
    pytest-asyncio>=0.21.0 \
    ruff>=0.1.0 \
    mypy>=1.6.0

# Install Jupyter for research notebooks
RUN pip install --no-cache-dir \
    jupyter>=1.0.0 \
    ipywidgets>=8.0.0 \
    jupyterlab>=4.0.0

# Copy full source
COPY --chown=spqr:spqr . .

# Install package in editable mode
RUN pip install --no-cache-dir -e . --no-deps

# Create required directories
RUN mkdir -p logs benchmarks/results intrusion_detection/models && \
    chown -R spqr:spqr logs benchmarks intrusion_detection/models

USER spqr

# Expose ports: API, FL Server, Gateway, Jupyter
EXPOSE 8000 8080 9443 8888

ENV SPQR_ENVIRONMENT=docker
ENV PYTHONPATH=/app

CMD ["spqr", "info"]

# ── Stage 3: prod ─────────────────────────────────────────────────────────────
FROM base AS prod

# Install API server dependencies
RUN pip install --no-cache-dir \
    fastapi>=0.104.0 \
    "uvicorn[standard]>=0.24.0" \
    pydantic>=2.0.0

# Copy only the necessary source files (no test/notebook/latex)
COPY --chown=spqr:spqr pqc_layer/ ./pqc_layer/
COPY --chown=spqr:spqr federated_learning/ ./federated_learning/
COPY --chown=spqr:spqr intrusion_detection/ ./intrusion_detection/
COPY --chown=spqr:spqr hybrid_migration/ ./hybrid_migration/
COPY --chown=spqr:spqr qkd_comparison/ ./qkd_comparison/
COPY --chown=spqr:spqr experiments/ ./experiments/
COPY --chown=spqr:spqr utils/ ./utils/
COPY --chown=spqr:spqr spqr_iomt/ ./spqr_iomt/
COPY --chown=spqr:spqr configs/ ./configs/
COPY --chown=spqr:spqr benchmarks/ ./benchmarks/
COPY --chown=spqr:spqr setup.py pyproject.toml requirements.txt README.md ./

# Install the package
RUN pip install --no-cache-dir -e . --no-deps

# Create runtime directories
RUN mkdir -p logs benchmarks/results intrusion_detection/models && \
    chown -R spqr:spqr /app

USER spqr

EXPOSE 8000 8080 9443

ENV SPQR_ENVIRONMENT=docker
ENV PYTHONPATH=/app

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/status || exit 1

CMD ["uvicorn", "spqr_iomt.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
