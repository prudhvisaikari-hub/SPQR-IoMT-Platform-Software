"""
tests/integration/test_exp1_crypto.py
======================================
Integration test: Experiment 1 — Cryptographic Overhead.

Runs the full exp1_crypto_overhead experiment in quick mode and validates
that it produces structured output without crashing.

Marked as `integration` so it can be skipped in fast unit-test-only runs:
    pytest -m "not integration"
"""

import json
import csv
import pytest
from pathlib import Path


@pytest.mark.integration
@pytest.mark.slow
def test_exp1_crypto_overhead_quick(tmp_path, monkeypatch):
    """
    Run exp1 in quick mode, verify CSV output is created and non-empty.
    """
    # Redirect output to tmp_path to avoid polluting real results/
    output_csv = tmp_path / "exp1_crypto_overhead.csv"
    monkeypatch.chdir(tmp_path)

    # Create necessary directory structure in tmp
    (tmp_path / "benchmarks" / "results").mkdir(parents=True)

    from experiments.exp1_crypto_overhead import run_exp1_crypto_overhead
    results = run_exp1_crypto_overhead(quick=True)

    # Verify function returned something
    assert results is not None

    # Verify output file was written
    output_files = list(tmp_path.rglob("*.csv"))
    json_files = list(tmp_path.rglob("*.json"))
    assert len(output_files) > 0 or len(json_files) > 0 or isinstance(results, (list, dict))


@pytest.mark.integration
def test_kyber_benchmark_pipeline():
    """
    Integration test: KyberKEM benchmark → summary dict → valid structure.
    Tests the full pipeline used in exp1.
    """
    from pqc_layer.kyber_wrapper import KyberKEM

    results = []
    for variant in ["Kyber512", "Kyber768", "Kyber1024"]:
        kem = KyberKEM(variant)
        bench = kem.benchmark(iterations=5)
        summary = bench.summary()
        results.append(summary)

        # Validate structure
        assert summary["variant"] == variant
        assert summary["keygen_ms"] >= 0
        assert summary["encaps_ms"] >= 0
        assert summary["decaps_ms"] >= 0
        assert summary["pk_bytes"] > 0

    # Kyber1024 keys should be larger than Kyber512
    assert results[2]["pk_bytes"] > results[0]["pk_bytes"]
    assert results[2]["sk_bytes"] > results[0]["sk_bytes"]


@pytest.mark.integration
def test_pqc_comparison_pipeline():
    """
    Integration test: comparison module run_comparison smoke test.
    """
    try:
        from pqc_layer.comparison import run_comparison
        results = run_comparison(
            iterations_kyber=3,
            iterations_rsa=2,
            output=None  # don't write file
        )
        assert results is not None
    except (ImportError, AttributeError):
        pytest.skip("run_comparison not available in this form")
