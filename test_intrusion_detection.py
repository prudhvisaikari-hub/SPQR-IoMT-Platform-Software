"""
tests/test_intrusion_detection.py
==================================
Unit tests for the AI-based Intrusion Detection System (IDS).

Covers:
- Attack class definitions
- Data generator output shapes
- IDS imports and class availability
- Evaluation metric helpers
"""

import numpy as np
import pytest

from intrusion_detection.lstm_ids import NETWORK_ATTACK_CLASSES, SIDE_CHANNEL_CLASSES


# ─────────────────────────────────────────────
# Attack class definitions
# ─────────────────────────────────────────────

class TestAttackClasses:
    def test_network_classes_present(self):
        assert 0 in NETWORK_ATTACK_CLASSES
        assert NETWORK_ATTACK_CLASSES[0] == "Normal"

    def test_network_classes_count(self):
        assert len(NETWORK_ATTACK_CLASSES) >= 4

    def test_side_channel_classes_present(self):
        assert 0 in SIDE_CHANNEL_CLASSES
        assert SIDE_CHANNEL_CLASSES[0] == "Normal_Crypto"

    def test_side_channel_classes_count(self):
        assert len(SIDE_CHANNEL_CLASSES) >= 3


# ─────────────────────────────────────────────
# Data generator
# ─────────────────────────────────────────────

class TestDataGenerator:
    def test_data_gen_importable(self):
        from intrusion_detection.data_gen import NetworkFlowGenerator  # noqa: F401
        assert NetworkFlowGenerator is not None

    def test_network_flow_generation_shape(self):
        from intrusion_detection.data_gen import NetworkFlowGenerator
        gen = NetworkFlowGenerator(n_samples=100, n_features=20, seed=42)
        X, y = gen.generate()
        assert X.shape == (100, 20)
        assert y.shape == (100,)

    def test_network_flow_labels_in_range(self):
        from intrusion_detection.data_gen import NetworkFlowGenerator
        gen = NetworkFlowGenerator(n_samples=50, seed=42)
        _, y = gen.generate()
        assert y.min() >= 0
        assert y.max() < len(NETWORK_ATTACK_CLASSES)

    def test_power_trace_generator_importable(self):
        try:
            from intrusion_detection.data_gen import PowerTraceGenerator  # noqa: F401
        except ImportError:
            pytest.skip("PowerTraceGenerator not in data_gen")


# ─────────────────────────────────────────────
# LSTM IDS
# ─────────────────────────────────────────────

class TestLSTMIDS:
    def test_ids_trainer_importable(self):
        from intrusion_detection.lstm_ids import IDSTrainer  # noqa: F401
        assert IDSTrainer is not None

    def test_ids_trainer_init_network(self):
        from intrusion_detection.lstm_ids import IDSTrainer
        trainer = IDSTrainer(model_type="network")
        assert trainer is not None

    def test_ids_trainer_init_side_channel(self):
        from intrusion_detection.lstm_ids import IDSTrainer
        trainer = IDSTrainer(model_type="side_channel")
        assert trainer is not None

    @pytest.mark.requires_torch
    def test_ids_trainer_train_smoke(self, tiny_network_dataset):
        """Smoke test: train for 1 epoch on tiny dataset, should not crash."""
        from intrusion_detection.lstm_ids import IDSTrainer
        X_train, _, y_train, _ = tiny_network_dataset
        trainer = IDSTrainer(model_type="network")
        trainer.train(X_train, y_train, epochs=1, batch_size=32)


# ─────────────────────────────────────────────
# Transformer IDS
# ─────────────────────────────────────────────

class TestTransformerIDS:
    def test_transformer_importable(self):
        from intrusion_detection.transformer_ids import TransformerIDS  # noqa: F401
        assert TransformerIDS is not None

    def test_transformer_init(self):
        from intrusion_detection.transformer_ids import TransformerIDS
        model = TransformerIDS(input_dim=20, num_classes=8)
        assert model is not None


# ─────────────────────────────────────────────
# Side-channel detector
# ─────────────────────────────────────────────

class TestSideChannelDetector:
    def test_side_channel_importable(self):
        from intrusion_detection.side_channel import SideChannelDetector  # noqa: F401
        assert SideChannelDetector is not None

    def test_detector_init(self):
        from intrusion_detection.side_channel import SideChannelDetector
        detector = SideChannelDetector()
        assert detector is not None


# ─────────────────────────────────────────────
# Evaluation
# ─────────────────────────────────────────────

class TestIDSEvaluation:
    def test_evaluate_importable(self):
        from intrusion_detection.evaluate import IDSEvaluator  # noqa: F401
        assert IDSEvaluator is not None

    def test_evaluate_basic_metrics(self):
        from intrusion_detection.evaluate import IDSEvaluator
        rng = np.random.default_rng(42)
        y_true = rng.integers(0, 2, size=100)
        y_pred = rng.integers(0, 2, size=100)
        evaluator = IDSEvaluator()
        metrics = evaluator.evaluate(y_true, y_pred)
        # Should return a dict with at least accuracy
        assert isinstance(metrics, dict)
        assert "accuracy" in metrics or "tpr" in metrics or len(metrics) > 0
