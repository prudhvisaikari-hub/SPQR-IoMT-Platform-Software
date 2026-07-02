# SPQR-IoMT Makefile
# ===================
# Convenience targets for common development tasks.
#
# Usage:
#   make install       Install package with dev extras
#   make test          Run unit tests with coverage
#   make lint          Lint + type check
#   make docker-up     Start all Docker services
#   make clean         Remove generated files

.DEFAULT_GOAL := help
.PHONY: help install install-full test test-integration lint format typecheck \
        security docker-build docker-up docker-down docker-logs \
        run-exp1 run-exp2 run-exp3 run-exp4 run-exp5 run-all-experiments \
        benchmark api-start fl-server clean docs

PYTHON   ?= python
PIP      ?= pip
PYTEST   ?= pytest
RUFF     ?= ruff
MYPY     ?= mypy
UVICORN  ?= uvicorn

# ─────────────────────────────────────────────
# Help
# ─────────────────────────────────────────────
help:
	@echo ""
	@echo "  SPQR-IoMT Development Commands"
	@echo "  ══════════════════════════════"
	@echo ""
	@echo "  Setup"
	@echo "    make install         Install package + dev extras"
	@echo "    make install-full    Install all extras (ML, crypto, API, hardware)"
	@echo "    make pre-commit      Install pre-commit hooks"
	@echo ""
	@echo "  Testing"
	@echo "    make test            Run unit tests with coverage report"
	@echo "    make test-integration Run integration tests"
	@echo "    make test-fast       Run only fast unit tests (no torch/liboqs)"
	@echo ""
	@echo "  Code Quality"
	@echo "    make lint            Run ruff linter"
	@echo "    make format          Auto-format with ruff"
	@echo "    make typecheck       Run mypy"
	@echo "    make security        Run bandit + safety"
	@echo ""
	@echo "  Experiments"
	@echo "    make run-exp1        Crypto overhead experiment"
	@echo "    make run-exp2        FL + DP tradeoff"
	@echo "    make run-exp3        HE inference"
	@echo "    make run-exp4        IDS detection"
	@echo "    make run-exp5        Quantum attack sim"
	@echo "    make run-all-experiments   All 5 experiments"
	@echo "    make benchmark       PQC crypto benchmark"
	@echo ""
	@echo "  Services"
	@echo "    make api-start       Start FastAPI REST server"
	@echo "    make fl-server       Start FL aggregation server"
	@echo ""
	@echo "  Docker"
	@echo "    make docker-build    Build Docker images"
	@echo "    make docker-up       Start all services"
	@echo "    make docker-down     Stop all services"
	@echo "    make docker-logs     Follow service logs"
	@echo ""
	@echo "  Misc"
	@echo "    make clean           Remove build artifacts and caches"
	@echo "    make info            Show spqr info"
	@echo ""

# ─────────────────────────────────────────────
# Setup
# ─────────────────────────────────────────────
install:
	$(PIP) install -e ".[dev,crypto]"

install-full:
	$(PIP) install -e ".[full,dev]"

pre-commit:
	$(PIP) install pre-commit
	pre-commit install
	pre-commit run --all-files

# ─────────────────────────────────────────────
# Testing
# ─────────────────────────────────────────────
test:
	$(PYTEST) tests/ \
		-m "not integration and not slow and not requires_torch and not requires_liboqs" \
		--cov=pqc_layer --cov=utils --cov=spqr_iomt \
		--cov-report=term-missing \
		--cov-report=html:htmlcov \
		-v

test-fast:
	$(PYTEST) tests/ \
		-m "unit" \
		-x -q

test-integration:
	$(PYTEST) tests/integration/ \
		-m "integration" \
		-v --tb=short

test-all:
	$(PYTEST) tests/ -v --cov=. --cov-report=term-missing

# ─────────────────────────────────────────────
# Code Quality
# ─────────────────────────────────────────────
lint:
	$(RUFF) check . --output-format=concise

format:
	$(RUFF) format .
	$(RUFF) check . --fix

typecheck:
	$(MYPY) spqr_iomt/ pqc_layer/ utils/ --ignore-missing-imports

security:
	bandit -r . --exclude paper1_latex,paper2_latex,notebooks,tests -c pyproject.toml
	safety check -r requirements.txt --short-report

check: lint typecheck security
	@echo "All checks passed."

# ─────────────────────────────────────────────
# Experiments
# ─────────────────────────────────────────────
run-exp1:
	$(PYTHON) experiments/exp1_crypto_overhead.py

run-exp2:
	$(PYTHON) experiments/exp2_fl_dp_tradeoff.py

run-exp3:
	$(PYTHON) experiments/exp3_he_inference.py

run-exp4:
	$(PYTHON) experiments/exp4_ids_detection.py

run-exp5:
	$(PYTHON) experiments/exp5_quantum_attack_sim.py

run-all-experiments:
	$(PYTHON) experiments/run_all_experiments.py

run-quick:
	$(PYTHON) experiments/run_all_experiments.py --quick

benchmark:
	spqr benchmark --variant all --compare-rsa

# ─────────────────────────────────────────────
# Services
# ─────────────────────────────────────────────
api-start:
	spqr api start --reload

fl-server:
	spqr server start

info:
	spqr info

# ─────────────────────────────────────────────
# Docker
# ─────────────────────────────────────────────
docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-up-jupyter:
	docker compose --profile jupyter up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

docker-fl:
	docker compose up -d fl-server fl-client-1 fl-client-2 fl-client-3

docker-api:
	docker compose up -d api

docker-clean:
	docker compose down -v --remove-orphans
	docker image rm spqr-iomt:latest spqr-iomt:dev 2>/dev/null || true

# ─────────────────────────────────────────────
# Cleanup
# ─────────────────────────────────────────────
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .eggs/ 2>/dev/null || true
	rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/ 2>/dev/null || true
	rm -rf htmlcov/ .coverage coverage.xml 2>/dev/null || true
	@echo "Cleaned."
