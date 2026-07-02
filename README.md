# SPQR-IoMT: Secure & Privacy-Preserving Quantum-Resilient IoMT Platform

[![CI](https://github.com/your-org/SPQR-IoMT/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/SPQR-IoMT/actions/workflows/ci.yml)
[![Docker](https://github.com/your-org/SPQR-IoMT/actions/workflows/docker.yml/badge.svg)](https://github.com/your-org/SPQR-IoMT/actions/workflows/docker.yml)
[![codecov](https://codecov.io/gh/your-org/SPQR-IoMT/branch/main/graph/badge.svg)](https://codecov.io/gh/your-org/SPQR-IoMT)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PyPI](https://img.shields.io/badge/PyPI-spqr--iomt-orange)](https://pypi.org/project/spqr-iomt/)

> A full-stack research platform combining Post-Quantum Cryptography, Federated Learning with Differential Privacy, and AI-driven Intrusion Detection for Internet of Medical Things (IoMT) deployments.

---

## Project Overview

| Dimension | Detail |
|---|---|
| **Domain** | IoMT Security, Post-Quantum Cryptography, Privacy-Preserving ML |
| **Target** | Hospital edge nodes, medical sensors (ventilators, infusion pumps, vitals monitors) |
| **Timeline** | 9 months (see `/docs/roadmap.md`) |
| **Goal** | Papers + Portfolio + Grant/Internship evidence |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      SPQR-IoMT Platform                     │
├───────────────┬──────────────────────┬──────────────────────┤
│  PQC Layer    │  Privacy-ML Layer    │  Security-AI Layer   │
│  (Kyber/NTRU) │  (FL + DP + HE)     │  (LSTM IDS + SCAD)  │
├───────────────┴──────────────────────┴──────────────────────┤
│              Hybrid Migration Gateway (RSA ↔ PQC)           │
├─────────────────────────────────────────────────────────────┤
│         IoMT Testbed  (RPi + ESP32 + Simulated Devices)     │
└─────────────────────────────────────────────────────────────┘
```

---

## Repository Structure

```
SPQR-IoMT/
├── pqc_layer/              # Kyber512/768/1024 implementation + benchmarks
│   ├── kyber_wrapper.py    # Python bindings via liboqs
│   ├── benchmark.py        # Crypto overhead measurement harness
│   ├── comparison.py       # RSA/ECC vs Kyber comparison
│   └── secure_channel.py   # DTLS-style secure telemetry protocol
│
├── federated_learning/     # FL + DP + HE pipeline
│   ├── fl_server.py        # Federated aggregation server (Flower)
│   ├── fl_client.py        # Hospital node client
│   ├── dp_trainer.py       # DP-SGD training with Opacus
│   ├── he_inference.py     # Homomorphic encrypted inference (SEAL/TenSEAL)
│   └── privacy_audit.py    # RDP/DP accounting
│
├── intrusion_detection/    # AI-driven IDS + side-channel detection
│   ├── data_gen.py         # Synthetic attack traffic + power trace generation
│   ├── lstm_ids.py         # LSTM-based anomaly detector
│   ├── transformer_ids.py  # Lightweight transformer variant
│   ├── side_channel.py     # Power trace side-channel classifier
│   └── evaluate.py         # TPR/FPR/ROC/AUC evaluation
│
├── hybrid_migration/       # Legacy RSA → PQC migration gateway
│   ├── gateway.py          # Dual-mode negotiation proxy
│   ├── handshake.py        # Classical/PQC hybrid handshake
│   └── migration_planner.py # Phased rollout simulation
│
├── qkd_comparison/         # BB84 simulation vs PQC feasibility
│   ├── bb84_sim.py         # BB84 protocol simulator
│   ├── channel_noise.py    # Quantum channel noise model
│   └── cost_analysis.py    # QKD vs PQC cost/latency comparison
│
├── benchmarks/             # Unified measurement harness
│   ├── run_all.py          # Run all benchmarks end-to-end
│   ├── energy_meter.py     # INA219/Monsoon power measurement
│   └── results/            # CSV/JSON benchmark outputs
│
├── experiments/            # Reproducible experiment scripts
│   ├── exp1_crypto_overhead.py
│   ├── exp2_fl_dp_tradeoff.py
│   ├── exp3_he_inference.py
│   ├── exp4_ids_detection.py
│   └── exp5_quantum_attack_sim.py
│
├── utils/                  # Shared utilities
│   ├── logger.py
│   ├── metrics.py
│   └── dataset_loader.py
│
├── docs/
│   ├── roadmap.md          # 9-month Gantt roadmap
│   ├── threat_model.md     # Formal threat model
│   ├── paper_outline_1.md  # PQC overhead paper outline
│   └── paper_outline_2.md  # FL+DP+HE in IoMT paper outline
│
├── spqr_iomt/              # Orchestration package (NEW)
│   ├── cli.py              # `spqr` CLI entry point
│   ├── config.py           # YAML config loader with env overrides
│   └── api/                # FastAPI REST server
├── configs/                # YAML configuration files
├── tests/                  # Unit + integration test suite
├── Makefile                # Developer convenience targets
├── Dockerfile              # Multi-stage Docker build
├── docker-compose.yml      # Full service stack
├── pyproject.toml          # PEP 517 build config + linting
├── requirements.txt
├── setup.py
└── README.md
```

---

## Quick Start

### Option 1: Python (Local)

```bash
# 1. Clone and install
git clone https://github.com/your-org/SPQR-IoMT
cd SPQR-IoMT
pip install -e ".[dev,crypto]"

# 2. Verify installation
spqr info

# 3. Run crypto benchmark
spqr benchmark --variant all --compare-rsa

# 4. Run all experiments (quick mode)
spqr run-experiment --quick

# 5. Start the REST API
spqr api start
# → Open http://localhost:8000/docs
```

### Option 2: Docker (Recommended)

```bash
# Start the full stack (FL server + 3 clients + gateway + API)
docker-compose up -d

# Check status
curl http://localhost:8000/status

# Start Jupyter (optional)
docker-compose --profile jupyter up -d jupyter
# → Open http://localhost:8888 (token: spqr-research)
```

### Option 3: liboqs (Real Kyber Hardware)

```bash
# Build liboqs for hardware-backed Kyber
sudo apt-get install cmake ninja-build libssl-dev
git clone --depth 1 https://github.com/open-quantum-safe/liboqs
cd liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja && sudo ninja install
pip install liboqs-python
```

---

## CLI Reference

```bash
spqr --help                           # Show all commands
spqr info                             # System info + component status
spqr config show                      # Display loaded configuration
spqr run-experiment 1 2 4 --quick     # Run experiments 1, 2, 4 in quick mode
spqr benchmark --variant Kyber768     # Benchmark a specific variant
spqr benchmark --compare-rsa          # Include RSA/ECC comparison
spqr server start --rounds 20         # Start FL aggregation server
spqr gateway start --mode hybrid      # Start RSA↔PQC migration gateway
spqr api start --port 8000 --reload   # Start REST API (dev mode)
```

---

## REST API

```bash
# Start API
spqr api start   # or: uvicorn spqr_iomt.api.main:app

# Endpoints
GET  /status                    # System health check
GET  /experiments               # List all experiments
POST /experiments/run           # Trigger an experiment
GET  /experiments/results/{id}  # Get experiment result
POST /benchmarks/run            # Run PQC benchmark
GET  /benchmarks/latest         # Latest benchmark summary
GET  /fl/status                 # Federated Learning status
POST /fl/start                  # Start FL server
GET  /docs                      # OpenAPI interactive docs
```

---

## Key Papers Targeted

1. **"Lightweight Lattice-Based Cryptography for Resource-Constrained IoMT Devices: A Comparative Overhead Study"** — IEEE TIFS / IoTDI
2. **"Federated Learning with Differential Privacy and Homomorphic Encryption for Multi-Hospital Vitals Prediction"** — IEEE JBHI / NeurIPS Privacy Workshop

---

## Datasets Used

| Dataset | Use |
|---|---|
| MIMIC-III | Vitals / ICU time-series for FL training |
| PhysioNet (MIMIC-IV Waveforms) | ECG/SpO2 for encrypted inference |
| UNSW-NB15 | Network intrusion baseline |
| IoT-23 | IoT-specific attack traffic |
| Custom testbed traces | Power side-channel + telemetry |

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Development setup
- Branching strategy
- Coding standards
- Running tests (`make test`)
- PR checklist

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.

---

## License
MIT License — open-source for research reuse.
