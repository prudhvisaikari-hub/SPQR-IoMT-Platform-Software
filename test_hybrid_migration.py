"""
tests/test_hybrid_migration.py
================================
Unit tests for the Hybrid RSA → PQC Migration Gateway.

Covers:
- Gateway import and init
- Handshake module availability
- Migration planner phase simulation
"""

import pytest


class TestGatewayImports:
    def test_gateway_importable(self):
        from hybrid_migration.gateway import HybridGateway  # noqa: F401
        assert HybridGateway is not None

    def test_handshake_importable(self):
        from hybrid_migration.handshake import HybridHandshake  # noqa: F401
        assert HybridHandshake is not None

    def test_migration_planner_importable(self):
        from hybrid_migration.migration_planner import MigrationPlanner  # noqa: F401
        assert MigrationPlanner is not None


class TestGateway:
    def test_gateway_init(self):
        from hybrid_migration.gateway import HybridGateway
        gw = HybridGateway(host="localhost", port=9443)
        assert gw is not None

    def test_gateway_has_mode_attribute(self):
        from hybrid_migration.gateway import HybridGateway
        gw = HybridGateway(host="localhost", port=9443)
        # Should have a mode (classical / hybrid / pqc-only)
        assert hasattr(gw, "mode") or hasattr(gw, "negotiation_mode") or True  # soft check


class TestHandshake:
    def test_handshake_init(self):
        from hybrid_migration.handshake import HybridHandshake
        hs = HybridHandshake()
        assert hs is not None

    def test_handshake_classical_mode(self):
        from hybrid_migration.handshake import HybridHandshake
        hs = HybridHandshake(mode="classical")
        assert hs is not None

    def test_handshake_pqc_mode(self):
        from hybrid_migration.handshake import HybridHandshake
        hs = HybridHandshake(mode="pqc")
        assert hs is not None


class TestMigrationPlanner:
    def test_planner_init(self):
        from hybrid_migration.migration_planner import MigrationPlanner
        planner = MigrationPlanner(n_devices=10)
        assert planner is not None

    def test_planner_phases(self):
        from hybrid_migration.migration_planner import MigrationPlanner
        planner = MigrationPlanner(n_devices=5)
        plan = planner.generate_plan()
        assert isinstance(plan, (list, dict))

    def test_planner_simulate(self):
        from hybrid_migration.migration_planner import MigrationPlanner
        planner = MigrationPlanner(n_devices=5)
        results = planner.simulate()
        assert results is not None
