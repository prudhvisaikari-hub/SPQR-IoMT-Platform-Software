"""
tests/test_pqc_layer.py
=======================
Unit tests for the Post-Quantum Cryptography layer.

Covers:
- KyberKEM: keygen, encapsulate, decapsulate (stub backend)
- KyberBenchmark: summary dict structure
- RSA_KEM and ECC_KEM: benchmark smoke tests
- KYBER_VARIANTS: metadata correctness
"""

import pytest
from pqc_layer.kyber_wrapper import (
    KyberKEM,
    KyberBenchmark,
    RSA_KEM,
    ECC_KEM,
    KYBER_VARIANTS,
    _LIBOQS_AVAILABLE,
)


# ─────────────────────────────────────────────
# KYBER_VARIANTS metadata
# ─────────────────────────────────────────────

class TestKyberVariants:
    def test_all_variants_present(self):
        assert set(KYBER_VARIANTS.keys()) == {"Kyber512", "Kyber768", "Kyber1024"}

    def test_security_levels(self):
        assert KYBER_VARIANTS["Kyber512"]["security_level"] == 1
        assert KYBER_VARIANTS["Kyber768"]["security_level"] == 3
        assert KYBER_VARIANTS["Kyber1024"]["security_level"] == 5

    def test_key_sizes_positive(self):
        for variant, meta in KYBER_VARIANTS.items():
            assert meta["pk_bytes"] > 0, f"{variant} pk_bytes must be positive"
            assert meta["sk_bytes"] > 0, f"{variant} sk_bytes must be positive"
            assert meta["ct_bytes"] > 0, f"{variant} ct_bytes must be positive"
            assert meta["ss_bytes"] == 32, f"{variant} ss must be 32 bytes"


# ─────────────────────────────────────────────
# KyberKEM: constructor
# ─────────────────────────────────────────────

class TestKyberKEMInit:
    def test_default_variant(self):
        kem = KyberKEM()
        assert kem.variant == "Kyber512"

    @pytest.mark.parametrize("variant", ["Kyber512", "Kyber768", "Kyber1024"])
    def test_all_variants_constructible(self, variant):
        kem = KyberKEM(variant)
        assert kem.variant == variant

    def test_invalid_variant_raises(self):
        with pytest.raises(ValueError, match="Unknown variant"):
            KyberKEM("Kyber256")

    def test_repr_contains_variant(self, kyber512_kem):
        r = repr(kyber512_kem)
        assert "Kyber512" in r
        assert "security_level" in r

    def test_security_level_property(self, kyber512_kem):
        assert kyber512_kem.security_level == 1


# ─────────────────────────────────────────────
# KyberKEM: keygen / encapsulate / decapsulate
# ─────────────────────────────────────────────

class TestKyberKEMOperations:
    def test_keygen_returns_bytes(self, kyber512_kem):
        pk, sk = kyber512_kem.keygen()
        assert isinstance(pk, bytes)
        assert isinstance(sk, bytes)

    def test_pk_length(self, kyber512_kem):
        pk, _ = kyber512_kem.keygen()
        assert len(pk) == KYBER_VARIANTS["Kyber512"]["pk_bytes"]

    def test_sk_length(self, kyber512_kem):
        _, sk = kyber512_kem.keygen()
        assert len(sk) == KYBER_VARIANTS["Kyber512"]["sk_bytes"]

    def test_encapsulate_returns_bytes(self, kyber512_kem):
        pk, _ = kyber512_kem.keygen()
        ct, ss = kyber512_kem.encapsulate(pk)
        assert isinstance(ct, bytes)
        assert isinstance(ss, bytes)

    def test_ciphertext_length(self, kyber512_kem):
        pk, _ = kyber512_kem.keygen()
        ct, _ = kyber512_kem.encapsulate(pk)
        assert len(ct) == KYBER_VARIANTS["Kyber512"]["ct_bytes"]

    def test_shared_secret_length(self, kyber512_kem):
        pk, _ = kyber512_kem.keygen()
        _, ss = kyber512_kem.encapsulate(pk)
        assert len(ss) == 32

    def test_full_cycle_runs(self, kyber512_kem):
        """full_cycle() should not raise and return 4-tuple of bytes."""
        result = kyber512_kem.full_cycle()
        assert len(result) == 4
        for item in result:
            assert isinstance(item, bytes)

    @pytest.mark.parametrize("variant", ["Kyber512", "Kyber768", "Kyber1024"])
    def test_all_variants_full_cycle(self, variant):
        kem = KyberKEM(variant)
        pk, sk, ct, ss = kem.full_cycle()
        assert isinstance(ss, bytes)
        assert len(ss) == 32


# ─────────────────────────────────────────────
# KyberBenchmark
# ─────────────────────────────────────────────

class TestKyberBenchmark:
    def test_benchmark_runs(self, kyber512_kem):
        result = kyber512_kem.benchmark(iterations=3)
        assert isinstance(result, KyberBenchmark)

    def test_benchmark_variant_matches(self, kyber512_kem):
        result = kyber512_kem.benchmark(iterations=2)
        assert result.variant == "Kyber512"

    def test_benchmark_positive_timings(self, kyber512_kem):
        result = kyber512_kem.benchmark(iterations=2)
        assert result.keygen_ns >= 0
        assert result.encaps_ns >= 0
        assert result.decaps_ns >= 0

    def test_benchmark_total_ns(self, kyber512_kem):
        result = kyber512_kem.benchmark(iterations=2)
        assert abs(result.total_ns - (result.keygen_ns + result.encaps_ns + result.decaps_ns)) < 1

    def test_summary_dict_keys(self, kyber512_kem):
        summary = kyber512_kem.benchmark(iterations=2).summary()
        expected_keys = {
            "variant", "keygen_ms", "encaps_ms", "decaps_ms",
            "total_ms", "pk_bytes", "sk_bytes", "ct_bytes", "ss_bytes", "iterations",
        }
        assert expected_keys.issubset(set(summary.keys()))

    def test_summary_values_non_negative(self, kyber512_kem):
        summary = kyber512_kem.benchmark(iterations=2).summary()
        for key in ("keygen_ms", "encaps_ms", "decaps_ms", "total_ms"):
            assert summary[key] >= 0, f"{key} should be non-negative"


# ─────────────────────────────────────────────
# RSA_KEM smoke test
# ─────────────────────────────────────────────

class TestRSAKEM:
    def test_benchmark_returns_dict(self):
        rsa = RSA_KEM(key_size=1024)  # small for speed
        result = rsa.benchmark(iterations=2)
        assert isinstance(result, dict)
        assert "keygen_ms" in result
        assert result["keygen_ms"] >= 0

    def test_scheme_name_in_result(self):
        rsa = RSA_KEM(key_size=1024)
        result = rsa.benchmark(iterations=1)
        assert "RSA" in result.get("scheme", "")


# ─────────────────────────────────────────────
# ECC_KEM smoke test
# ─────────────────────────────────────────────

class TestECCKEM:
    def test_benchmark_returns_dict(self):
        ecc = ECC_KEM()
        result = ecc.benchmark(iterations=2)
        assert isinstance(result, dict)
        assert "scheme" in result
        assert result.get("keygen_ms", -1) >= 0 or "error" in result
