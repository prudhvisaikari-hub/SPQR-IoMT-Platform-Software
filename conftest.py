"""
tests/conftest.py
=================
Shared pytest fixtures for the SPQR-IoMT test suite.

Fixtures here are automatically available to all test modules without
explicit import.
"""

import numpy as np
import pytest

from spqr_iomt.config import SPQRConfig, load_config


# ─────────────────────────────────────────────
# Config fixtures
# ─────────────────────────────────────────────

@pytest.fixture(scope="session")
def default_config() -> SPQRConfig:
    """Load default SPQR-IoMT configuration."""
    return load_config()


@pytest.fixture(scope="session")
def pqc_config(default_config: SPQRConfig):
    return default_config.pqc


@pytest.fixture(scope="session")
def ids_config(default_config: SPQRConfig):
    return default_config.ids


# ─────────────────────────────────────────────
# Synthetic dataset fixtures
# ─────────────────────────────────────────────

@pytest.fixture(scope="module")
def tiny_network_dataset():
    """
    Tiny synthetic network flow dataset for IDS tests.
    Returns (X_train, X_test, y_train, y_test) with minimal samples.
    """
    rng = np.random.default_rng(42)
    n_samples = 200
    n_features = 20
    n_classes = 4
    X = rng.standard_normal((n_samples, n_features)).astype(np.float32)
    y = rng.integers(0, n_classes, size=n_samples)
    split = int(0.8 * n_samples)
    return X[:split], X[split:], y[:split], y[split:]


@pytest.fixture(scope="module")
def tiny_power_trace_dataset():
    """Tiny synthetic power trace dataset for side-channel tests."""
    rng = np.random.default_rng(43)
    n_samples = 100
    seq_len = 50
    n_features = 1
    n_classes = 4
    X = rng.standard_normal((n_samples, seq_len, n_features)).astype(np.float32)
    y = rng.integers(0, n_classes, size=n_samples)
    split = int(0.8 * n_samples)
    return X[:split], X[split:], y[:split], y[split:]


@pytest.fixture(scope="module")
def tiny_vitals_dataset():
    """Tiny synthetic vitals time-series for FL tests."""
    rng = np.random.default_rng(44)
    n_clients = 3
    n_samples_each = 50
    n_features = 5
    datasets = []
    for _ in range(n_clients):
        X = rng.standard_normal((n_samples_each, n_features)).astype(np.float32)
        y = rng.integers(0, 2, size=n_samples_each)
        datasets.append((X, y))
    return datasets


# ─────────────────────────────────────────────
# KyberKEM fixture
# ─────────────────────────────────────────────

@pytest.fixture(scope="session")
def kyber512_kem():
    """A KyberKEM instance using Kyber512 variant (stub or liboqs)."""
    from pqc_layer.kyber_wrapper import KyberKEM
    return KyberKEM("Kyber512")


@pytest.fixture(scope="session")
def kyber768_kem():
    """A KyberKEM instance using Kyber768 variant."""
    from pqc_layer.kyber_wrapper import KyberKEM
    return KyberKEM("Kyber768")
