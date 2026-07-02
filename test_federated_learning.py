"""
tests/test_federated_learning.py
=================================
Unit tests for the Federated Learning + DP + HE modules.
"""

import numpy as np
import pytest

from spqr_iomt.config import DPConfig


# ─────────────────────────────────────────────
# Privacy audit config
# ─────────────────────────────────────────────

class TestDPConfig:
    def test_default_epsilon_values(self):
        cfg = DPConfig()
        assert 1.0 in cfg.epsilon_values
        assert 0.5 in cfg.epsilon_values

    def test_default_delta_small(self):
        cfg = DPConfig()
        assert cfg.delta < 1e-4

    def test_from_dict_override(self):
        cfg = DPConfig.from_dict({"epsilon_values": [0.1, 1.0], "delta": 1e-6})
        assert cfg.delta == 1e-6
        assert 0.1 in cfg.epsilon_values


# ─────────────────────────────────────────────
# FL modules import smoke tests
# ─────────────────────────────────────────────

class TestFLImports:
    def test_fl_server_importable(self):
        """fl_server must be importable without crashing."""
        import federated_learning.fl_server as fs  # noqa: F401
        assert fs is not None

    def test_fl_client_importable(self):
        import federated_learning.fl_client as fc  # noqa: F401
        assert fc is not None

    def test_dp_trainer_importable(self):
        import federated_learning.dp_trainer as dp  # noqa: F401
        assert dp is not None

    def test_he_inference_importable(self):
        import federated_learning.he_inference as he  # noqa: F401
        assert he is not None

    def test_privacy_audit_importable(self):
        import federated_learning.privacy_audit as pa  # noqa: F401
        assert pa is not None


# ─────────────────────────────────────────────
# DP Trainer
# ─────────────────────────────────────────────

class TestDPTrainer:
    def test_dp_trainer_has_required_attributes(self):
        from federated_learning.dp_trainer import DPTrainer
        trainer = DPTrainer(epsilon=1.0, delta=1e-5)
        assert hasattr(trainer, "epsilon")
        assert hasattr(trainer, "delta")
        assert trainer.epsilon == 1.0

    def test_dp_trainer_epsilon_values(self):
        from federated_learning.dp_trainer import DPTrainer
        for eps in [0.5, 1.0, 3.0, 10.0]:
            trainer = DPTrainer(epsilon=eps, delta=1e-5)
            assert trainer.epsilon == eps


# ─────────────────────────────────────────────
# Privacy Audit
# ─────────────────────────────────────────────

class TestPrivacyAudit:
    def test_privacy_audit_importable(self):
        from federated_learning.privacy_audit import PrivacyAuditor  # noqa: F401
        assert PrivacyAuditor is not None

    def test_auditor_init(self):
        from federated_learning.privacy_audit import PrivacyAuditor
        auditor = PrivacyAuditor()
        assert auditor is not None


# ─────────────────────────────────────────────
# HE Inference
# ─────────────────────────────────────────────

class TestHEInference:
    def test_he_inference_importable(self):
        from federated_learning.he_inference import HEInference  # noqa: F401
        assert HEInference is not None

    def test_he_inference_init(self):
        """HEInference should construct without error (TenSEAL may not be available)."""
        try:
            from federated_learning.he_inference import HEInference
            he = HEInference()
            assert he is not None
        except ImportError:
            pytest.skip("TenSEAL not available")


# ─────────────────────────────────────────────
# FL Config
# ─────────────────────────────────────────────

class TestFLConfig:
    def test_fl_config_defaults(self, default_config):
        fl = default_config.federated_learning
        assert fl.server.port == 8080
        assert fl.client.local_epochs == 5
        assert fl.differential_privacy.delta == pytest.approx(1e-5, abs=1e-10)
