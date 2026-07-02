"""
spqr_iomt/config.py
===================
Centralised configuration loader for SPQR-IoMT.

Loads from (in order of increasing priority):
  1. configs/default.yaml  — shipped defaults
  2. configs/<env>.yaml    — environment-specific overrides  (optional)
  3. Environment variables  — SPQR_<SECTION>_<KEY>=value

Usage:
    from spqr_iomt.config import load_config, SPQRConfig

    cfg = load_config()                          # uses default.yaml
    cfg = load_config("configs/docker.yaml")     # explicit path
    print(cfg.pqc.default_variant)               # "Kyber768"
    print(cfg.federated_learning.server.port)    # 8080
"""

from __future__ import annotations

import os
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import yaml  # type: ignore
    _YAML_AVAILABLE = True
except ImportError:
    _YAML_AVAILABLE = False

logger = logging.getLogger(__name__)

# Root directory of the project (two levels up from this file)
_PROJECT_ROOT = Path(__file__).parent.parent
_DEFAULT_CONFIG = _PROJECT_ROOT / "configs" / "default.yaml"


# ─────────────────────────────────────────────────────────────────────────────
# Sub-config dataclasses
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class PQCConfig:
    default_variant: str = "Kyber768"
    benchmark_iterations: int = 200
    rsa_key_sizes: List[int] = field(default_factory=lambda: [2048, 4096])
    output_csv: str = "benchmarks/results/exp1_crypto_overhead.csv"

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "PQCConfig":
        return cls(
            default_variant=d.get("default_variant", cls.default_variant),
            benchmark_iterations=d.get("benchmark_iterations", cls.benchmark_iterations),
            rsa_key_sizes=d.get("rsa_key_sizes", cls.rsa_key_sizes),
            output_csv=d.get("output_csv", cls.output_csv),
        )


@dataclass
class FLServerConfig:
    host: str = "0.0.0.0"
    port: int = 8080
    num_rounds: int = 10
    min_clients: int = 2
    min_available_clients: int = 2

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FLServerConfig":
        return cls(**{k: d[k] for k in d if k in cls.__dataclass_fields__})  # type: ignore[attr-defined]


@dataclass
class FLClientConfig:
    server_address: str = "localhost:8080"
    local_epochs: int = 5
    batch_size: int = 32
    learning_rate: float = 0.01

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FLClientConfig":
        return cls(**{k: d[k] for k in d if k in cls.__dataclass_fields__})  # type: ignore[attr-defined]


@dataclass
class DPConfig:
    epsilon_values: List[float] = field(default_factory=lambda: [0.5, 1.0, 3.0, 10.0])
    delta: float = 1e-5
    max_grad_norm: float = 1.0
    noise_multiplier: float = 1.0

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "DPConfig":
        return cls(**{k: d[k] for k in d if k in cls.__dataclass_fields__})  # type: ignore[attr-defined]


@dataclass
class FLConfig:
    server: FLServerConfig = field(default_factory=FLServerConfig)
    client: FLClientConfig = field(default_factory=FLClientConfig)
    differential_privacy: DPConfig = field(default_factory=DPConfig)
    output_json: str = "benchmarks/results/exp2_fl_dp_tradeoff.json"

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FLConfig":
        return cls(
            server=FLServerConfig.from_dict(d.get("server", {})),
            client=FLClientConfig.from_dict(d.get("client", {})),
            differential_privacy=DPConfig.from_dict(d.get("differential_privacy", {})),
            output_json=d.get("output_json", cls.output_json),
        )


@dataclass
class IDSConfig:
    model_type: str = "network"
    architecture: str = "bilstm"
    epochs: int = 30
    batch_size: int = 64
    learning_rate: float = 0.001
    hidden_size: int = 128
    num_layers: int = 2
    dropout: float = 0.3
    model_save_dir: str = "intrusion_detection/models"
    output_json: str = "benchmarks/results/exp4_ids_detection.json"

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "IDSConfig":
        training = d.get("training", {})
        return cls(
            model_type=d.get("model_type", cls.model_type),
            architecture=d.get("architecture", cls.architecture),
            epochs=training.get("epochs", cls.epochs),
            batch_size=training.get("batch_size", cls.batch_size),
            learning_rate=training.get("learning_rate", cls.learning_rate),
            hidden_size=training.get("hidden_size", cls.hidden_size),
            num_layers=training.get("num_layers", cls.num_layers),
            dropout=training.get("dropout", cls.dropout),
            model_save_dir=d.get("model_save_dir", cls.model_save_dir),
            output_json=d.get("output_json", cls.output_json),
        )


@dataclass
class QKDConfig:
    num_qubits: int = 1000
    eve_interception_rate: float = 0.3
    channel_error_rate: float = 0.05
    hospital_counts: List[int] = field(default_factory=lambda: [5, 10, 20])
    output_json: str = "benchmarks/results/exp5_quantum_attack.json"

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "QKDConfig":
        bb84 = d.get("bb84", {})
        cost = d.get("cost_analysis", {})
        return cls(
            num_qubits=bb84.get("num_qubits", cls.num_qubits),
            eve_interception_rate=bb84.get("eve_interception_rate", cls.eve_interception_rate),
            channel_error_rate=bb84.get("channel_error_rate", cls.channel_error_rate),
            hospital_counts=cost.get("hospital_counts", cls.hospital_counts),
            output_json=d.get("output_json", cls.output_json),
        )


@dataclass
class APIConfig:
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    workers: int = 1
    cors_origins: List[str] = field(default_factory=lambda: ["*"])

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "APIConfig":
        return cls(**{k: d[k] for k in d if k in cls.__dataclass_fields__})  # type: ignore[attr-defined]


# ─────────────────────────────────────────────────────────────────────────────
# Root config
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class SPQRConfig:
    """
    Root configuration object for all SPQR-IoMT modules.

    Attributes:
        environment: Deployment context (development | production | docker)
        log_level:   Logging verbosity
        output_dir:  Base directory for experiment outputs
        seed:        Global random seed
        pqc:         Post-Quantum Cryptography settings
        federated_learning: FL + DP settings
        ids:         Intrusion Detection settings
        qkd:         QKD / BB84 settings
        api:         REST API settings
    """
    environment: str = "development"
    log_level: str = "INFO"
    log_file: str = "logs/spqr_iomt.log"
    output_dir: str = "benchmarks/results"
    seed: int = 42
    pqc: PQCConfig = field(default_factory=PQCConfig)
    federated_learning: FLConfig = field(default_factory=FLConfig)
    ids: IDSConfig = field(default_factory=IDSConfig)
    qkd: QKDConfig = field(default_factory=QKDConfig)
    api: APIConfig = field(default_factory=APIConfig)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "SPQRConfig":
        return cls(
            environment=d.get("environment", cls.environment),
            log_level=d.get("log_level", cls.log_level),
            log_file=d.get("log_file", cls.log_file),
            output_dir=d.get("output_dir", cls.output_dir),
            seed=d.get("seed", cls.seed),
            pqc=PQCConfig.from_dict(d.get("pqc", {})),
            federated_learning=FLConfig.from_dict(d.get("federated_learning", {})),
            ids=IDSConfig.from_dict(d.get("ids", {})),
            qkd=QKDConfig.from_dict(d.get("qkd", {})),
            api=APIConfig.from_dict(d.get("api", {})),
        )


# ─────────────────────────────────────────────────────────────────────────────
# Loader
# ─────────────────────────────────────────────────────────────────────────────

def _deep_merge(base: Dict, override: Dict) -> Dict:
    """Recursively merge override into base (override wins on conflicts)."""
    result = dict(base)
    for key, val in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(val, dict):
            result[key] = _deep_merge(result[key], val)
        else:
            result[key] = val
    return result


def _apply_env_overrides(d: Dict) -> Dict:
    """
    Apply environment variable overrides with SPQR_ prefix.

    Mapping rules:
      SPQR_LOG_LEVEL=DEBUG          → d["log_level"] = "DEBUG"
      SPQR_PQC_BENCHMARK_ITERATIONS=500 → d["pqc"]["benchmark_iterations"] = 500
      SPQR_FL_SERVER_PORT=9090      → d["federated_learning"]["server"]["port"] = 9090
    """
    for env_key, env_val in os.environ.items():
        if not env_key.startswith("SPQR_"):
            continue
        parts = env_key[5:].lower().split("_", maxsplit=1)
        if len(parts) == 1:
            key = parts[0]
            if key in d:
                d[key] = _cast(env_val, type(d[key]))
        elif len(parts) == 2:
            section, sub = parts
            if section in d and isinstance(d[section], dict):
                sub_parts = sub.split("_", maxsplit=1)
                if len(sub_parts) == 1 and sub_parts[0] in d[section]:
                    d[section][sub_parts[0]] = _cast(env_val, type(d[section][sub_parts[0]]))
    return d


def _cast(val: str, typ: type) -> Any:
    """Cast string env var to the target type."""
    if typ is bool:
        return val.lower() in ("1", "true", "yes")
    if typ is int:
        return int(val)
    if typ is float:
        return float(val)
    return val


def load_config(override_path: Optional[str] = None) -> SPQRConfig:
    """
    Load SPQR-IoMT configuration.

    Args:
        override_path: Optional path to a YAML file that overrides defaults.
                       If None, uses configs/default.yaml only.

    Returns:
        SPQRConfig populated from YAML + environment variables.

    Raises:
        FileNotFoundError: If override_path is given but does not exist.
        ImportError: If PyYAML is not installed.
    """
    if not _YAML_AVAILABLE:
        logger.warning("PyYAML not installed — using default configuration values.")
        return SPQRConfig()

    # Load base defaults
    if _DEFAULT_CONFIG.exists():
        with open(_DEFAULT_CONFIG, encoding="utf-8") as f:
            data: Dict[str, Any] = yaml.safe_load(f) or {}
    else:
        logger.warning("configs/default.yaml not found — using built-in defaults.")
        data = {}

    # Load override file
    if override_path:
        override_file = Path(override_path)
        if not override_file.exists():
            raise FileNotFoundError(f"Config override not found: {override_path}")
        with open(override_file, encoding="utf-8") as f:
            override_data = yaml.safe_load(f) or {}
        data = _deep_merge(data, override_data)

    # Apply env variable overrides
    data = _apply_env_overrides(data)

    return SPQRConfig.from_dict(data)


# Singleton for convenience
_config: Optional[SPQRConfig] = None


def get_config() -> SPQRConfig:
    """Return the global singleton config (loading defaults on first call)."""
    global _config
    if _config is None:
        _config = load_config()
    return _config
