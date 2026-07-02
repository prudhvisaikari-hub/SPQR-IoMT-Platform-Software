"""
spqr_iomt/api/main.py
======================
FastAPI REST API for SPQR-IoMT experiment control.

Start with:
    uvicorn spqr_iomt.api.main:app --host 0.0.0.0 --port 8000
    # or via CLI:
    spqr api start

Endpoints:
    GET  /status                    — System health check
    GET  /experiments               — List all experiments + cached results
    POST /experiments/run           — Trigger an experiment asynchronously
    GET  /experiments/results/{id}  — Get result for experiment {id}
    POST /benchmarks/run            — Run PQC benchmark
    GET  /benchmarks/latest         — Get latest benchmark summary
    GET  /fl/status                 — Federated Learning status
    POST /fl/start                  — Start FL server (background)
    GET  /docs                      — OpenAPI interactive docs (auto)
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from spqr_iomt import __version__
from spqr_iomt.config import load_config
from spqr_iomt.api.models import (
    BenchmarkRequest,
    BenchmarkResponse,
    ErrorResponse,
    ExperimentID,
    ExperimentListResponse,
    ExperimentResult,
    ExperimentStatus,
    FLStatus,
    RunExperimentRequest,
    StartFLRequest,
    SystemStatus,
)

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# App initialization
# ─────────────────────────────────────────────────────────────────────────────

cfg = load_config()

app = FastAPI(
    title="SPQR-IoMT API",
    description=(
        "REST API for controlling SPQR-IoMT experiments, benchmarks, "
        "and federated learning. Visit `/docs` for interactive documentation."
    ),
    version=__version__,
    contact={
        "name": "SPQR-IoMT Research Team",
        "url": "https://github.com/your-org/SPQR-IoMT",
        "email": "research@spqr-iomt.dev",
    },
    license_info={"name": "MIT"},
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=cfg.api.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────────────────────
# State
# ─────────────────────────────────────────────────────────────────────────────

_start_time = time.time()
_experiment_results: Dict[int, ExperimentResult] = {}
_latest_benchmark: Optional[Dict[str, Any]] = None
_fl_status = FLStatus(server_running=False)


# ─────────────────────────────────────────────────────────────────────────────
# Helper: component availability
# ─────────────────────────────────────────────────────────────────────────────

def _component_status() -> Dict[str, str]:
    components = {}

    try:
        import oqs  # noqa: F401
        components["liboqs"] = "available"
    except ImportError:
        components["liboqs"] = "not installed"

    try:
        import torch  # noqa: F401
        components["torch"] = f"available ({torch.__version__})"
    except ImportError:
        components["torch"] = "not installed"

    try:
        import tenseal  # noqa: F401
        components["tenseal"] = f"available ({tenseal.__version__})"
    except ImportError:
        components["tenseal"] = "not installed"

    try:
        import flwr  # noqa: F401
        components["flwr"] = f"available ({flwr.__version__})"
    except ImportError:
        components["flwr"] = "not installed"

    return components


# ─────────────────────────────────────────────────────────────────────────────
# Background task: run experiment
# ─────────────────────────────────────────────────────────────────────────────

_EXP_NAMES = {
    1: "Cryptographic Overhead",
    2: "FL + DP Privacy-Utility Tradeoff",
    3: "Homomorphic Encryption Inference",
    4: "IDS Detection (LSTM / Transformer)",
    5: "Quantum Attack Simulation (BB84)",
}


async def _run_experiment_task(exp_id: int, quick: bool):
    """Background task that executes a research experiment."""
    global _experiment_results

    _experiment_results[exp_id] = ExperimentResult(
        experiment_id=exp_id,
        name=_EXP_NAMES.get(exp_id, f"Experiment {exp_id}"),
        status=ExperimentStatus.RUNNING,
    )

    t0 = time.time()
    try:
        from experiments.run_all_experiments import (
            exp1_crypto_overhead, exp2_fl_dp_tradeoff, exp3_he_inference,
            exp4_ids_detection, exp5_quantum_attack_sim,
        )
        exp_map = {1: exp1_crypto_overhead, 2: exp2_fl_dp_tradeoff,
                   3: exp3_he_inference, 4: exp4_ids_detection, 5: exp5_quantum_attack_sim}

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, lambda: exp_map[exp_id](quick=quick))
        duration = time.time() - t0

        _experiment_results[exp_id] = ExperimentResult(
            experiment_id=exp_id,
            name=_EXP_NAMES[exp_id],
            status=ExperimentStatus.COMPLETED,
            results=result if isinstance(result, dict) else {"output": str(result)},
            duration_seconds=round(duration, 2),
        )
        logger.info("Experiment %d completed in %.2fs", exp_id, duration)

    except Exception as e:
        logger.exception("Experiment %d failed: %s", exp_id, e)
        _experiment_results[exp_id] = ExperimentResult(
            experiment_id=exp_id,
            name=_EXP_NAMES.get(exp_id, f"Experiment {exp_id}"),
            status=ExperimentStatus.FAILED,
            error=str(e),
            duration_seconds=round(time.time() - t0, 2),
        )


# ─────────────────────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/status", response_model=SystemStatus, tags=["System"])
async def get_status():
    """System health check and component availability."""
    components = _component_status()
    overall = "ok" if len([v for v in components.values() if "not installed" in v]) < 4 else "degraded"
    return SystemStatus(
        status=overall,
        version=__version__,
        environment=cfg.environment,
        components=components,
        uptime_seconds=round(time.time() - _start_time, 1),
    )


@app.get("/experiments", response_model=ExperimentListResponse, tags=["Experiments"])
async def list_experiments():
    """List all experiments and their current status / cached results."""
    results = []
    for exp_id, name in _EXP_NAMES.items():
        if exp_id in _experiment_results:
            results.append(_experiment_results[exp_id])
        else:
            results.append(ExperimentResult(
                experiment_id=exp_id,
                name=name,
                status=ExperimentStatus.PENDING,
            ))
    return ExperimentListResponse(experiments=results, total=len(results))


@app.post("/experiments/run", response_model=ExperimentResult,
          status_code=status.HTTP_202_ACCEPTED, tags=["Experiments"])
async def run_experiment(request: RunExperimentRequest, background_tasks: BackgroundTasks):
    """
    Trigger a research experiment asynchronously.

    The experiment runs in the background. Poll
    `GET /experiments/results/{experiment_id}` for the result.
    """
    exp_id = request.experiment_id.value

    # Check if already running
    current = _experiment_results.get(exp_id)
    if current and current.status == ExperimentStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Experiment {exp_id} is already running.",
        )

    # Queue as background task
    background_tasks.add_task(_run_experiment_task, exp_id, request.quick)

    return ExperimentResult(
        experiment_id=exp_id,
        name=_EXP_NAMES[exp_id],
        status=ExperimentStatus.PENDING,
    )


@app.get("/experiments/results/{experiment_id}", response_model=ExperimentResult,
         tags=["Experiments"])
async def get_experiment_result(experiment_id: int):
    """Fetch the result of a specific experiment."""
    if experiment_id not in _EXP_NAMES:
        raise HTTPException(status_code=404, detail=f"Experiment {experiment_id} does not exist.")

    if experiment_id not in _experiment_results:
        return ExperimentResult(
            experiment_id=experiment_id,
            name=_EXP_NAMES[experiment_id],
            status=ExperimentStatus.PENDING,
        )
    return _experiment_results[experiment_id]


@app.post("/benchmarks/run", response_model=BenchmarkResponse, tags=["Benchmarks"])
async def run_benchmark(request: BenchmarkRequest):
    """Run a PQC cryptographic benchmark and return results."""
    global _latest_benchmark

    from pqc_layer.kyber_wrapper import KyberKEM, KYBER_VARIANTS

    variants = (list(KYBER_VARIANTS.keys())
                if request.variant == "all"
                else [request.variant.value])

    results = []
    for v in variants:
        kem = KyberKEM(v)
        loop = asyncio.get_event_loop()
        bench = await loop.run_in_executor(None, lambda k=kem: k.benchmark(request.iterations))
        results.append(bench.summary())

    _latest_benchmark = {"results": results, "timestamp": datetime.now(timezone.utc).isoformat()}
    return BenchmarkResponse(
        results=results,
        timestamp=_latest_benchmark["timestamp"],
    )


@app.get("/benchmarks/latest", response_model=BenchmarkResponse, tags=["Benchmarks"])
async def get_latest_benchmark():
    """Return the most recently run benchmark results."""
    if _latest_benchmark is None:
        raise HTTPException(status_code=404, detail="No benchmarks have been run yet.")
    return _latest_benchmark


@app.get("/fl/status", response_model=FLStatus, tags=["Federated Learning"])
async def get_fl_status():
    """Get the current Federated Learning server status."""
    return _fl_status


@app.post("/fl/start", response_model=FLStatus, status_code=status.HTTP_202_ACCEPTED,
          tags=["Federated Learning"])
async def start_fl_server(request: StartFLRequest, background_tasks: BackgroundTasks):
    """Start the Federated Learning aggregation server in the background."""
    global _fl_status

    if _fl_status.server_running:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="FL server is already running.",
        )

    async def _start_fl():
        global _fl_status
        try:
            from federated_learning.fl_server import start_server
            _fl_status = FLStatus(
                server_running=True,
                server_address=f"{request.host}:{request.port}",
                current_round=0,
                total_rounds=request.num_rounds,
                connected_clients=0,
            )
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: start_server(
                    host=request.host, port=request.port, num_rounds=request.num_rounds
                )
            )
        except Exception as e:
            logger.error("FL server failed: %s", e)
        finally:
            _fl_status = FLStatus(server_running=False)

    background_tasks.add_task(_start_fl)
    return FLStatus(
        server_running=True,
        server_address=f"{request.host}:{request.port}",
        total_rounds=request.num_rounds,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Startup / shutdown events
# ─────────────────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    logger.info("SPQR-IoMT API v%s starting up (env=%s)", __version__, cfg.environment)
    # Pre-check output dirs
    Path(cfg.output_dir).mkdir(parents=True, exist_ok=True)
    Path("logs").mkdir(exist_ok=True)


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("SPQR-IoMT API shutting down.")
