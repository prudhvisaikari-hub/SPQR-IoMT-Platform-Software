# Contributing to SPQR-IoMT

Thank you for your interest in contributing to **SPQR-IoMT** — the Secure & Privacy-Preserving Quantum-Resilient IoMT Platform!

This document covers: development setup, branching strategy, coding standards, running tests, and submitting pull requests.

---

## Table of Contents
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Branching Strategy](#branching-strategy)
- [Coding Standards](#coding-standards)
- [Running Tests](#running-tests)
- [Submitting Pull Requests](#submitting-pull-requests)
- [Research Integrity](#research-integrity)
- [Commit Conventions](#commit-conventions)

---

## Development Setup

### Prerequisites
- Python 3.9–3.11
- Git
- Docker (optional, for multi-service testing)
- `make` (optional, for convenience targets)

### 1. Clone and Install

```bash
git clone https://github.com/your-org/SPQR-IoMT.git
cd SPQR-IoMT

# Install with dev extras (crypto + testing + linting)
pip install -e ".[dev,crypto]"

# Or full install (includes ML, HE, FL — slower)
pip install -e ".[full,dev]"
```

### 2. Install Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install
```

This runs `ruff`, `mypy`, and `bandit` automatically on every commit.

### 3. liboqs (Optional — for Real Kyber)

```bash
# Linux / macOS
sudo apt-get install cmake ninja-build libssl-dev
git clone --depth 1 https://github.com/open-quantum-safe/liboqs
cd liboqs && mkdir build && cd build
cmake -GNinja -DCMAKE_INSTALL_PREFIX=/usr/local ..
ninja && sudo ninja install
pip install liboqs-python
```

Without liboqs, all tests run using the built-in **stub backend** which is safe for development.

### 4. Verify Setup

```bash
spqr info            # Should show component availability
make test            # Should pass all unit tests
```

---

## Project Structure

```
SPQR-IoMT/
├── spqr_iomt/           # Orchestration package (CLI + API + config)
│   ├── cli.py           # `spqr` CLI entry point
│   ├── config.py        # YAML configuration loader
│   └── api/             # FastAPI REST server
├── pqc_layer/           # Post-Quantum Cryptography (Kyber, RSA, ECC)
├── federated_learning/  # FL + DP + HE modules
├── intrusion_detection/ # AI IDS (BiLSTM, Transformer, side-channel)
├── hybrid_migration/    # RSA → PQC migration gateway
├── qkd_comparison/      # BB84 simulation + QKD vs PQC analysis
├── experiments/         # Reproducible experiment scripts
├── benchmarks/          # Benchmark harness + results
├── utils/               # Shared logging, metrics, dataset loader
├── tests/               # Unit and integration tests
├── configs/             # YAML configuration files
├── docs/                # Research documentation
├── notebooks/           # Jupyter analysis notebooks
└── hardware_sim/        # Hardware emulation (RPi, STM32, INA219)
```

---

## Branching Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable, release-ready code |
| `dev` | Integration branch for feature branches |
| `feature/<name>` | New features or experiments |
| `fix/<name>` | Bug fixes |
| `release/v<version>` | Release preparation |

**Workflow:**
1. Branch from `dev`: `git checkout -b feature/my-feature dev`
2. Develop and commit following the conventions below
3. Open a PR to `dev` (not `main`)
4. After review and CI pass, merge to `dev`
5. Periodically, `dev` → `main` via a release PR

---

## Coding Standards

### Style
- **Formatter:** `ruff format` (Black-compatible)
- **Linter:** `ruff check`
- **Line length:** 100 characters
- **Imports:** isort-style, grouped (stdlib → third-party → first-party)

### Type Hints
All public functions and methods **must** have type hints:

```python
def benchmark(self, iterations: int = 100) -> KyberBenchmark:
    ...
```

### Docstrings
All public modules, classes, and functions must have Google-style docstrings:

```python
def load_config(override_path: Optional[str] = None) -> SPQRConfig:
    """
    Load SPQR-IoMT configuration.

    Args:
        override_path: Optional path to a YAML override file.

    Returns:
        SPQRConfig populated from YAML + environment variables.

    Raises:
        FileNotFoundError: If override_path is given but does not exist.
    """
```

### Logging
Use the centralised logger — never `print()` in library code:

```python
from utils.logger import get_logger
logger = get_logger(__name__)
logger.info("Running Kyber benchmark...")
```

### Fallback Imports
All optional dependencies must be guarded:

```python
try:
    import torch
    _TORCH_AVAILABLE = True
except ImportError:
    _TORCH_AVAILABLE = False
```

---

## Running Tests

```bash
# Fast unit tests (no ML, no liboqs required)
make test

# Include integration tests
make test-integration

# All tests with full coverage
make test-all

# Run a specific test file
pytest tests/test_pqc_layer.py -v

# Run only tests matching a keyword
pytest tests/ -k "kyber" -v
```

### Test Markers

| Marker | Meaning |
|---|---|
| `unit` | Fast, no external deps |
| `integration` | Requires module stack |
| `slow` | Long-running (skip with `-m "not slow"`) |
| `requires_torch` | Needs PyTorch installed |
| `requires_liboqs` | Needs liboqs installed |

---

## Submitting Pull Requests

1. **Ensure CI passes locally:** `make check test`
2. **Update CHANGELOG.md** — add your change under `[Unreleased]`
3. **Open a PR to `dev`** with the provided PR template filled out
4. **Link any related issues** in the PR description
5. **Wait for review** — at least one approving review required for merge

---

## Research Integrity

SPQR-IoMT is an academic research platform. Please uphold:

- **Reproducibility:** All experiments must run with a fixed seed and produce deterministic results
- **No real patient data:** Never commit MIMIC-III or any real clinical data. Use synthetic datasets
- **Honest benchmarks:** Do not cherry-pick results; report all runs
- **Citation:** If you implement or adapt a published algorithm, cite the paper in the docstring

---

## Commit Conventions

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short summary>

<optional body>

<optional footer>
```

| Type | When to use |
|---|---|
| `feat` | New feature or experiment |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `test` | Adding or updating tests |
| `refactor` | Code restructuring without behavior change |
| `perf` | Performance improvement |
| `ci` | CI/CD changes |
| `chore` | Maintenance (dependencies, build) |

**Examples:**
```
feat(pqc): add Kyber1024 hardware benchmark on RPi 4B
fix(fl): correct FedAvg aggregation weight calculation
docs(readme): add Docker quick-start section
test(ids): add integration test for BiLSTM evaluation
```

---

## Code of Conduct

This project follows the [Contributor Covenant](https://www.contributor-covenant.org/) v2.1. Please be respectful and constructive in all interactions.

---

## Questions?

Open an issue with the label `question` or email `research@spqr-iomt.dev`.
