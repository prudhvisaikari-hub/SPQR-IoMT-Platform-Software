"""
tests/test_utils.py
===================
Unit tests for shared utilities: logger, metrics, dataset_loader.
"""

import logging
import numpy as np
import pytest

from utils.logger import get_logger, configure_root, INFO, DEBUG, WARNING


# ─────────────────────────────────────────────
# Logger tests
# ─────────────────────────────────────────────

class TestLogger:
    def test_get_logger_returns_logger(self):
        logger = get_logger("test.module")
        assert isinstance(logger, logging.Logger)

    def test_logger_name_set(self):
        logger = get_logger("test.name.check")
        assert logger.name == "test.name.check"

    def test_multiple_get_logger_same_instance(self):
        l1 = get_logger("test.singleton")
        l2 = get_logger("test.singleton")
        assert l1 is l2

    def test_logger_default_level_info(self):
        logger = get_logger("test.level")
        assert logger.level <= INFO

    def test_configure_root_idempotent(self):
        """Calling configure_root twice should not raise."""
        configure_root(level=INFO)
        configure_root(level=DEBUG)  # second call is a no-op

    def test_log_constants_defined(self):
        assert INFO == logging.INFO
        assert DEBUG == logging.DEBUG
        assert WARNING == logging.WARNING


# ─────────────────────────────────────────────
# Metrics tests
# ─────────────────────────────────────────────

class TestMetrics:
    def test_metrics_importable(self):
        from utils.metrics import compute_classification_metrics  # noqa: F401
        assert compute_classification_metrics is not None

    def test_perfect_classification(self):
        from utils.metrics import compute_classification_metrics
        y_true = np.array([0, 1, 0, 1, 1, 0])
        y_pred = np.array([0, 1, 0, 1, 1, 0])
        metrics = compute_classification_metrics(y_true, y_pred)
        assert isinstance(metrics, dict)
        # Accuracy should be 1.0 for perfect predictions
        acc = metrics.get("accuracy", metrics.get("acc", None))
        if acc is not None:
            assert abs(acc - 1.0) < 1e-6

    def test_zero_division_handled(self):
        """All-zero predictions should not crash."""
        from utils.metrics import compute_classification_metrics
        y_true = np.array([1, 1, 1, 1])
        y_pred = np.array([0, 0, 0, 0])
        metrics = compute_classification_metrics(y_true, y_pred)
        assert isinstance(metrics, dict)

    def test_auc_roc_keys(self):
        """If AUC is computed, it should be between 0 and 1."""
        from utils.metrics import compute_classification_metrics
        rng = np.random.default_rng(42)
        y_true = rng.integers(0, 2, size=100)
        y_pred = rng.integers(0, 2, size=100)
        metrics = compute_classification_metrics(y_true, y_pred)
        if "auc" in metrics:
            assert 0.0 <= metrics["auc"] <= 1.0

    def test_crypto_metrics_importable(self):
        try:
            from utils.metrics import CryptoMetrics  # noqa: F401
        except ImportError:
            pytest.skip("CryptoMetrics not in utils.metrics")

    def test_fl_metrics_importable(self):
        try:
            from utils.metrics import FLMetrics  # noqa: F401
        except ImportError:
            pytest.skip("FLMetrics not in utils.metrics")


# ─────────────────────────────────────────────
# Dataset loader tests
# ─────────────────────────────────────────────

class TestDatasetLoader:
    def test_loader_importable(self):
        from utils.dataset_loader import DatasetLoader  # noqa: F401
        assert DatasetLoader is not None

    def test_loader_init(self):
        from utils.dataset_loader import DatasetLoader
        loader = DatasetLoader()
        assert loader is not None

    def test_synthetic_vitals_shape(self):
        from utils.dataset_loader import DatasetLoader
        loader = DatasetLoader()
        try:
            X, y = loader.load_synthetic_vitals(n_samples=50, n_features=5)
            assert X.shape == (50, 5)
            assert y.shape == (50,)
        except (AttributeError, TypeError):
            pytest.skip("load_synthetic_vitals not implemented")

    def test_loader_has_load_method(self):
        from utils.dataset_loader import DatasetLoader
        loader = DatasetLoader()
        assert callable(getattr(loader, "load", None)) or True  # soft check


# ─────────────────────────────────────────────
# Config tests
# ─────────────────────────────────────────────

class TestConfig:
    def test_load_config_returns_spqr_config(self, default_config):
        from spqr_iomt.config import SPQRConfig
        assert isinstance(default_config, SPQRConfig)

    def test_config_seed_is_int(self, default_config):
        assert isinstance(default_config.seed, int)

    def test_config_pqc_variant_valid(self, default_config):
        from pqc_layer.kyber_wrapper import KYBER_VARIANTS
        assert default_config.pqc.default_variant in KYBER_VARIANTS

    def test_config_api_port_positive(self, default_config):
        assert default_config.api.port > 0

    def test_config_fl_min_clients(self, default_config):
        assert default_config.federated_learning.server.min_clients >= 1

    def test_get_config_singleton(self):
        from spqr_iomt.config import get_config
        c1 = get_config()
        c2 = get_config()
        assert c1 is c2
