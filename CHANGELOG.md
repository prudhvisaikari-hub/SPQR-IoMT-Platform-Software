# Changelog

All notable changes to **SPQR-IoMT** are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

_Upcoming changes go here during development._

---

## [1.0.0] — 2026-07-02

### Added

**Core Platform**
- `pqc_layer/` — CRYSTALS-Kyber KEM (512/768/1024) via liboqs, with pure-Python stub fallback
- `pqc_layer/secure_channel.py` — DTLS-style PQC secure telemetry protocol
- `pqc_layer/comparison.py` — RSA/ECC vs Kyber comparative benchmark harness
- `federated_learning/` — Flower-based FL server + client with FedAvg + DPFedAvg strategies
- `federated_learning/dp_trainer.py` — Opacus DP-SGD integration with RDP accounting
- `federated_learning/he_inference.py` — TenSEAL CKKS homomorphic encrypted inference
- `federated_learning/privacy_audit.py` — Per-hospital privacy budget auditing
- `intrusion_detection/lstm_ids.py` — BiLSTM-Attention IDS for network + side-channel detection
- `intrusion_detection/transformer_ids.py` — Lightweight Transformer IDS variant
- `intrusion_detection/side_channel.py` — Power trace side-channel classifier
- `intrusion_detection/data_gen.py` — Synthetic attack traffic + power trace generation
- `hybrid_migration/gateway.py` — Dual-mode RSA ↔ PQC negotiation proxy
- `hybrid_migration/handshake.py` — Classical/PQC hybrid handshake state machine
- `hybrid_migration/migration_planner.py` — Phased rollout simulation
- `qkd_comparison/bb84_sim.py` — Full BB84 quantum key distribution simulator with Eve detection
- `qkd_comparison/channel_noise.py` — Quantum channel noise model
- `qkd_comparison/cost_analysis.py` — QKD vs PQC cost/latency comparison
- `hardware_sim/` — Full hardware emulation (RPi 4B, RPi Pico, STM32F4, INA219, oscilloscope)
- `experiments/` — Five reproducible research experiments (exp1–exp5)
- `benchmarks/run_all.py` — Unified benchmark harness with CSV/JSON output
- `utils/` — Centralised logging, metrics, and dataset loader

**Software Engineering (v1.0.0 release)**
- `pyproject.toml` — PEP 517/518 build config with `ruff`, `mypy`, `pytest`, `bandit` settings
- `spqr_iomt/` — Orchestration package (CLI, API, config loader)
- `spqr_iomt/cli.py` — Rich Click CLI (`spqr info|config|run-experiment|benchmark|server|gateway|api`)
- `spqr_iomt/config.py` — Typed YAML config loader with env variable overrides (`SPQR_*`)
- `spqr_iomt/api/main.py` — FastAPI REST server with async experiment execution
- `spqr_iomt/api/models.py` — Pydantic request/response models
- `configs/default.yaml` — Global default configuration for all modules
- `configs/docker.yaml` — Docker-specific configuration overrides
- `tests/` — Unit tests (6 modules) + integration tests with pytest markers
- `tests/conftest.py` — Shared fixtures (config, synthetic datasets, KyberKEM)
- `.github/workflows/ci.yml` — GitHub Actions CI: lint → test (3 Python versions) → security → build
- `.github/workflows/docker.yml` — Docker build + push to GHCR on tagged releases
- `.github/PULL_REQUEST_TEMPLATE.md` — PR checklist
- `.github/ISSUE_TEMPLATE/` — Bug report + feature request YAML templates
- `Dockerfile` — Multi-stage build (base / dev / prod)
- `docker-compose.yml` — Full service stack (FL server + 3 clients + gateway + API + Jupyter)
- `.dockerignore` — Exclude build artifacts, models, and LaTeX outputs from Docker context
- `Makefile` — Developer convenience targets (`make test`, `make docker-up`, etc.)
- `.pre-commit-config.yaml` — Pre-commit hooks: ruff, mypy, bandit, standard checks
- `CONTRIBUTING.md` — Contribution guide (setup, style, branching, PR process)
- `CHANGELOG.md` — This file

**Documentation**
- `README.md` — Updated with badges, Docker quickstart, CLI reference, and API docs
- `docs/roadmap.md` — 9-month Gantt research roadmap
- `docs/threat_model.md` — Formal IoMT threat model
- `docs/paper_outline_1.md` — PQC overhead paper (IEEE TIFS target)
- `docs/paper_outline_2.md` — FL+DP+HE paper (IEEE JBHI target)
- `docs/hardware_setup_guide.md` — RPi + STM32 + INA219 setup guide
- `docs/submission_checklist.md` — Journal submission checklist

### Dependencies
- Python 3.9–3.11 support
- Core: `numpy`, `scikit-learn`, `click`, `rich`, `pyyaml`, `tqdm`
- Crypto: `cryptography`, `pycryptodome`, `liboqs-python` (optional)
- ML: `torch`, `opacus`, `tenseal`, `flwr` (optional extras)
- API: `fastapi`, `uvicorn`, `pydantic` (optional extra)
- Dev: `pytest`, `ruff`, `mypy`, `bandit`, `pre-commit`

---

[Unreleased]: https://github.com/your-org/SPQR-IoMT/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/your-org/SPQR-IoMT/releases/tag/v1.0.0
