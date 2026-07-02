"""
spqr_iomt/api/models.py
========================
Pydantic request/response models for the SPQR-IoMT REST API.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class ExperimentID(int, Enum):
    CRYPTO_OVERHEAD = 1
    FL_DP_TRADEOFF = 2
    HE_INFERENCE = 3
    IDS_DETECTION = 4
    QUANTUM_ATTACK_SIM = 5


class KyberVariant(str, Enum):
    KYBER512 = "Kyber512"
    KYBER768 = "Kyber768"
    KYBER1024 = "Kyber1024"


class ExperimentStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ─────────────────────────────────────────────
# Status / Health
# ─────────────────────────────────────────────

class SystemStatus(BaseModel):
    status: str = Field(description="Overall system status: ok | degraded | error")
    version: str = Field(description="SPQR-IoMT package version")
    environment: str = Field(description="Deployment environment")
    components: Dict[str, str] = Field(
        description="Component availability: liboqs, torch, tenseal, flwr"
    )
    uptime_seconds: float = Field(description="API server uptime in seconds")


# ─────────────────────────────────────────────
# Experiments
# ─────────────────────────────────────────────

class RunExperimentRequest(BaseModel):
    experiment_id: ExperimentID = Field(description="Experiment number 1-5")
    quick: bool = Field(default=False, description="Run in quick mode (fewer iterations)")
    output_dir: Optional[str] = Field(default=None, description="Override output directory")

    model_config = {"json_schema_extra": {"example": {"experiment_id": 1, "quick": True}}}


class ExperimentResult(BaseModel):
    experiment_id: int
    name: str
    status: ExperimentStatus
    output_path: Optional[str] = None
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    duration_seconds: Optional[float] = None


class ExperimentListResponse(BaseModel):
    experiments: List[ExperimentResult]
    total: int


# ─────────────────────────────────────────────
# Benchmarks
# ─────────────────────────────────────────────

class BenchmarkRequest(BaseModel):
    variant: KyberVariant = Field(default=KyberVariant.KYBER768)
    iterations: int = Field(default=100, ge=1, le=10000)
    compare_rsa: bool = Field(default=False)


class VariantBenchmark(BaseModel):
    variant: str
    backend: str
    keygen_ms: float
    encaps_ms: float
    decaps_ms: float
    total_ms: float
    pk_bytes: int
    sk_bytes: int
    ct_bytes: int
    ss_bytes: int
    iterations: int


class BenchmarkResponse(BaseModel):
    results: List[Dict[str, Any]]
    timestamp: str


# ─────────────────────────────────────────────
# Federated Learning
# ─────────────────────────────────────────────

class FLStatus(BaseModel):
    server_running: bool
    server_address: Optional[str] = None
    current_round: Optional[int] = None
    total_rounds: Optional[int] = None
    connected_clients: Optional[int] = None
    latest_accuracy: Optional[float] = None


class StartFLRequest(BaseModel):
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8080, ge=1024, le=65535)
    num_rounds: int = Field(default=10, ge=1, le=1000)
    min_clients: int = Field(default=2, ge=1)
    epsilon: Optional[float] = Field(default=1.0, description="Differential privacy budget")


# ─────────────────────────────────────────────
# Error
# ─────────────────────────────────────────────

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    suggestion: Optional[str] = None
