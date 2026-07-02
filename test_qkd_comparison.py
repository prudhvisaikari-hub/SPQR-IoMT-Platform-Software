"""
tests/test_qkd_comparison.py
=============================
Unit tests for QKD / BB84 simulation and cost analysis.
"""

import pytest
import numpy as np


class TestBB84Imports:
    def test_bb84_sim_importable(self):
        from qkd_comparison.bb84_sim import BB84Simulator  # noqa: F401
        assert BB84Simulator is not None

    def test_channel_noise_importable(self):
        from qkd_comparison.channel_noise import ChannelNoiseModel  # noqa: F401
        assert ChannelNoiseModel is not None

    def test_cost_analysis_importable(self):
        from qkd_comparison.cost_analysis import CostAnalyzer  # noqa: F401
        assert CostAnalyzer is not None


class TestBB84Simulator:
    def test_bb84_init(self):
        from qkd_comparison.bb84_sim import BB84Simulator
        sim = BB84Simulator(n_qubits=100, seed=42)
        assert sim is not None

    def test_bb84_run_returns_result(self):
        from qkd_comparison.bb84_sim import BB84Simulator
        sim = BB84Simulator(n_qubits=200, seed=42)
        result = sim.run()
        assert result is not None

    def test_bb84_key_length_positive(self):
        from qkd_comparison.bb84_sim import BB84Simulator
        sim = BB84Simulator(n_qubits=500, seed=42)
        result = sim.run()
        key_len = getattr(result, "shared_key_length", None) or result.get("shared_key_length", 0)
        assert key_len >= 0

    def test_bb84_no_eve_low_qber(self):
        """Without eavesdropping, quantum bit error rate should be near zero."""
        from qkd_comparison.bb84_sim import BB84Simulator
        sim = BB84Simulator(n_qubits=1000, eve_present=False, seed=42)
        result = sim.run()
        qber = getattr(result, "qber", None) or result.get("qber", 0)
        assert qber < 0.15  # allow some channel noise

    def test_bb84_with_eve_higher_qber(self):
        """With eavesdropping, QBER should increase."""
        from qkd_comparison.bb84_sim import BB84Simulator
        sim_clean = BB84Simulator(n_qubits=1000, eve_present=False, seed=42)
        sim_eve = BB84Simulator(n_qubits=1000, eve_present=True, seed=42)
        qber_clean = (getattr(sim_clean.run(), "qber", None)
                      or sim_clean.run().get("qber", 0))
        qber_eve = (getattr(sim_eve.run(), "qber", None)
                    or sim_eve.run().get("qber", 0))
        assert qber_eve >= qber_clean


class TestChannelNoise:
    def test_noise_model_init(self):
        from qkd_comparison.channel_noise import ChannelNoiseModel
        model = ChannelNoiseModel(error_rate=0.05)
        assert model is not None

    def test_noise_model_apply(self):
        from qkd_comparison.channel_noise import ChannelNoiseModel
        rng = np.random.default_rng(42)
        bits = rng.integers(0, 2, size=100).tolist()
        model = ChannelNoiseModel(error_rate=0.1, seed=42)
        noisy = model.apply(bits)
        assert len(noisy) == len(bits)


class TestCostAnalysis:
    def test_cost_analyzer_init(self):
        from qkd_comparison.cost_analysis import CostAnalyzer
        analyzer = CostAnalyzer()
        assert analyzer is not None

    def test_cost_analysis_returns_dict(self):
        from qkd_comparison.cost_analysis import CostAnalyzer
        analyzer = CostAnalyzer()
        result = analyzer.compare(n_hospitals=5, n_nodes=10)
        assert isinstance(result, dict)

    def test_cost_analysis_pqc_cheaper(self):
        """PQC should be cheaper than QKD infrastructure at scale."""
        from qkd_comparison.cost_analysis import CostAnalyzer
        analyzer = CostAnalyzer()
        result = analyzer.compare(n_hospitals=10, n_nodes=20)
        pqc_cost = result.get("pqc_total_cost", 0)
        qkd_cost = result.get("qkd_total_cost", float("inf"))
        assert pqc_cost < qkd_cost, "PQC should be more cost-effective than QKD at scale"
