"""
spqr_iomt/cli.py
================
Rich Click-based CLI for SPQR-IoMT.

Entry point: `spqr` (registered via pyproject.toml [project.scripts])

Commands:
    spqr info                     — Show versions, hardware check
    spqr config show              — Display loaded configuration
    spqr run-experiment [1-5]     — Run research experiments
    spqr benchmark                — Run crypto benchmarks
    spqr server start|stop|status — Federated Learning server control
    spqr gateway start            — Start hybrid migration gateway
    spqr api start                — Start the REST API server

Usage:
    spqr --help
    spqr run-experiment 1 --quick
    spqr benchmark --variant Kyber768 --iterations 100
    spqr api start --port 8000
"""

import sys
import logging
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from spqr_iomt import __version__, __description__
from spqr_iomt.config import load_config, SPQRConfig

console = Console()
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def _print_banner():
    banner = Text()
    banner.append("SPQR", style="bold cyan")
    banner.append("-IoMT", style="bold white")
    banner.append(f"  v{__version__}", style="dim")
    console.print(Panel(banner, subtitle="Quantum-Resilient IoMT Platform", border_style="cyan"))


def _get_config(config_file: Optional[str]) -> SPQRConfig:
    try:
        return load_config(config_file)
    except Exception as e:
        console.print(f"[red]Config error:[/red] {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# Root group
# ─────────────────────────────────────────────

@click.group()
@click.version_option(version=__version__, prog_name="spqr")
@click.option("--config", "-c", default=None, metavar="PATH",
              help="Path to YAML config file (overrides default.yaml)")
@click.pass_context
def main(ctx: click.Context, config: Optional[str]):
    """SPQR-IoMT — Secure & Privacy-Preserving Quantum-Resilient IoMT Platform."""
    ctx.ensure_object(dict)
    ctx.obj["config"] = config


# ─────────────────────────────────────────────
# info
# ─────────────────────────────────────────────

@main.command()
@click.pass_context
def info(ctx: click.Context):
    """Show system info, versions, and hardware availability."""
    _print_banner()
    cfg = _get_config(ctx.obj.get("config"))

    table = Table(title="Environment", box=box.ROUNDED)
    table.add_column("Component", style="cyan", no_wrap=True)
    table.add_column("Status", style="green")
    table.add_column("Details", style="dim")

    # Python
    import platform
    table.add_row("Python", f"{platform.python_version()}", platform.platform())

    # PyTorch
    try:
        import torch
        table.add_row("PyTorch", f"[green]✓[/green] {torch.__version__}",
                      "CUDA" if torch.cuda.is_available() else "CPU only")
    except ImportError:
        table.add_row("PyTorch", "[yellow]✗ not installed[/yellow]", "ML features disabled")

    # liboqs
    try:
        import oqs
        table.add_row("liboqs", "[green]✓ available[/green]", "Hardware Kyber enabled")
    except ImportError:
        table.add_row("liboqs", "[yellow]✗ not installed[/yellow]", "Using stub backend")

    # TenSEAL
    try:
        import tenseal
        table.add_row("TenSEAL", f"[green]✓[/green] {tenseal.__version__}", "HE inference enabled")
    except ImportError:
        table.add_row("TenSEAL", "[yellow]✗ not installed[/yellow]", "HE features disabled")

    # Flower (FL)
    try:
        import flwr
        table.add_row("Flower (FL)", f"[green]✓[/green] {flwr.__version__}", "Federated Learning ready")
    except ImportError:
        table.add_row("Flower (FL)", "[yellow]✗ not installed[/yellow]", "FL features disabled")

    # Cryptography
    try:
        import cryptography
        table.add_row("cryptography", f"[green]✓[/green] {cryptography.__version__}", "RSA/ECC available")
    except ImportError:
        table.add_row("cryptography", "[yellow]✗ not installed[/yellow]", "")

    table.add_row("Config", f"[cyan]{cfg.environment}[/cyan]",
                  f"log_level={cfg.log_level}")
    table.add_row("Output dir", cfg.output_dir, "")

    console.print(table)
    console.print(f"\n[dim]{__description__}[/dim]")


# ─────────────────────────────────────────────
# config
# ─────────────────────────────────────────────

@main.group()
def config():
    """Configuration management commands."""


@config.command("show")
@click.pass_context
def config_show(ctx: click.Context):
    """Display the loaded configuration."""
    cfg = _get_config(ctx.obj.get("config"))

    table = Table(title="SPQR-IoMT Configuration", box=box.ROUNDED)
    table.add_column("Section", style="cyan")
    table.add_column("Key", style="white")
    table.add_column("Value", style="green")

    table.add_row("global", "environment", cfg.environment)
    table.add_row("global", "log_level", cfg.log_level)
    table.add_row("global", "output_dir", cfg.output_dir)
    table.add_row("global", "seed", str(cfg.seed))
    table.add_row("pqc", "default_variant", cfg.pqc.default_variant)
    table.add_row("pqc", "benchmark_iterations", str(cfg.pqc.benchmark_iterations))
    table.add_row("fl.server", "port", str(cfg.federated_learning.server.port))
    table.add_row("fl.server", "num_rounds", str(cfg.federated_learning.server.num_rounds))
    table.add_row("fl.client", "local_epochs", str(cfg.federated_learning.client.local_epochs))
    table.add_row("dp", "epsilon_values", str(cfg.federated_learning.differential_privacy.epsilon_values))
    table.add_row("ids", "architecture", cfg.ids.architecture)
    table.add_row("ids", "epochs", str(cfg.ids.epochs))
    table.add_row("api", "port", str(cfg.api.port))

    console.print(table)


# ─────────────────────────────────────────────
# run-experiment
# ─────────────────────────────────────────────

@main.command("run-experiment")
@click.argument("exp_ids", nargs=-1, type=click.IntRange(1, 5))
@click.option("--quick", is_flag=True, help="Run in fast mode (fewer iterations)")
@click.option("--output-dir", default=None, help="Override output directory")
@click.pass_context
def run_experiment(ctx: click.Context, exp_ids, quick: bool, output_dir: Optional[str]):
    """
    Run SPQR-IoMT research experiments.

    EXP_IDS: One or more experiment numbers (1-5). Defaults to all.

      1 — Cryptographic Overhead (Kyber vs RSA/ECC)
      2 — FL + DP Privacy-Utility Tradeoff
      3 — Homomorphic Encryption Inference
      4 — IDS Detection (LSTM / Transformer)
      5 — Quantum Attack Simulation (BB84)
    """
    _print_banner()

    if not exp_ids:
        exp_ids = tuple(range(1, 6))

    console.print(f"[cyan]Running experiments:[/cyan] {list(exp_ids)}")
    console.print(f"[cyan]Quick mode:[/cyan] {quick}\n")

    try:
        from experiments.run_all_experiments import (
            exp1_crypto_overhead,
            exp2_fl_dp_tradeoff,
            exp3_he_inference,
            exp4_ids_detection,
            exp5_quantum_attack_sim,
        )

        exp_map = {
            1: ("Cryptographic Overhead", exp1_crypto_overhead),
            2: ("FL + DP Tradeoff", exp2_fl_dp_tradeoff),
            3: ("HE Inference", exp3_he_inference),
            4: ("IDS Detection", exp4_ids_detection),
            5: ("Quantum Attack Sim", exp5_quantum_attack_sim),
        }

        for exp_id in sorted(exp_ids):
            name, fn = exp_map[exp_id]
            with console.status(f"[bold green]Running Exp {exp_id}: {name}..."):
                try:
                    fn(quick=quick)
                    console.print(f"[green]✓[/green] Exp {exp_id} ({name}) complete")
                except Exception as e:
                    console.print(f"[red]✗[/red] Exp {exp_id} failed: {e}")

    except ImportError as e:
        console.print(f"[red]Import error:[/red] {e}")
        console.print("Run: [cyan]pip install spqr-iomt[full][/cyan]")
        sys.exit(1)


# ─────────────────────────────────────────────
# benchmark
# ─────────────────────────────────────────────

@main.command()
@click.option("--variant", "-v",
              type=click.Choice(["Kyber512", "Kyber768", "Kyber1024", "all"]),
              default="all", show_default=True)
@click.option("--iterations", "-n", default=100, show_default=True,
              help="Number of KEM cycles per variant")
@click.option("--compare-rsa", is_flag=True, help="Also benchmark RSA-2048/4096")
def benchmark(variant: str, iterations: int, compare_rsa: bool):
    """Run PQC cryptographic benchmarks."""
    _print_banner()

    from pqc_layer.kyber_wrapper import KyberKEM, KYBER_VARIANTS

    variants = list(KYBER_VARIANTS.keys()) if variant == "all" else [variant]

    table = Table(title="Kyber KEM Benchmark Results", box=box.ROUNDED)
    table.add_column("Variant", style="cyan")
    table.add_column("Backend", style="dim")
    table.add_column("Keygen (ms)", justify="right")
    table.add_column("Encaps (ms)", justify="right")
    table.add_column("Decaps (ms)", justify="right")
    table.add_column("Total (ms)", justify="right", style="bold")
    table.add_column("PK size", justify="right")
    table.add_column("CT size", justify="right")

    for v in variants:
        kem = KyberKEM(v)
        with console.status(f"Benchmarking {v} ({iterations} iterations)..."):
            result = kem.benchmark(iterations=iterations)
        s = result.summary()
        backend = "liboqs" if "liboqs" in repr(kem) else "stub"
        table.add_row(
            v, backend,
            f"{s['keygen_ms']:.3f}", f"{s['encaps_ms']:.3f}",
            f"{s['decaps_ms']:.3f}", f"{s['total_ms']:.3f}",
            f"{s['pk_bytes']} B", f"{s['ct_bytes']} B",
        )

    if compare_rsa:
        from pqc_layer.kyber_wrapper import RSA_KEM, ECC_KEM
        for key_size in [2048, 4096]:
            rsa = RSA_KEM(key_size=key_size)
            with console.status(f"Benchmarking RSA-{key_size}..."):
                r = rsa.benchmark(iterations=max(10, iterations // 10))
            table.add_row(
                f"RSA-{key_size}", "cryptography",
                f"{r['keygen_ms']:.3f}", "N/A", "N/A",
                f"{r['keygen_ms']:.3f}", "N/A", "N/A",
            )
        ecc = ECC_KEM()
        with console.status("Benchmarking ECC-P256..."):
            er = ecc.benchmark(iterations=max(10, iterations // 5))
        table.add_row(
            "ECC-P256", "cryptography",
            f"{er.get('keygen_ms', 0):.3f}", "N/A", "N/A",
            f"{er.get('keygen_ms', 0):.3f}", "N/A", "N/A",
        )

    console.print(table)


# ─────────────────────────────────────────────
# server (FL)
# ─────────────────────────────────────────────

@main.group()
def server():
    """Federated Learning server management."""


@server.command("start")
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=8080, show_default=True)
@click.option("--rounds", default=10, show_default=True)
@click.pass_context
def server_start(ctx: click.Context, host: str, port: int, rounds: int):
    """Start the Federated Learning aggregation server."""
    console.print(f"[green]Starting FL server[/green] at {host}:{port} for {rounds} rounds...")
    try:
        from federated_learning.fl_server import start_server
        start_server(host=host, port=port, num_rounds=rounds)
    except ImportError:
        console.print("[red]Flower not installed.[/red] Run: pip install spqr-iomt[ml]")
        sys.exit(1)


# ─────────────────────────────────────────────
# gateway
# ─────────────────────────────────────────────

@main.group()
def gateway():
    """Hybrid Migration Gateway management."""


@gateway.command("start")
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=9443, show_default=True)
@click.option("--mode", type=click.Choice(["classical", "hybrid", "pqc"]),
              default="hybrid", show_default=True)
def gateway_start(host: str, port: int, mode: str):
    """Start the hybrid RSA ↔ PQC migration gateway."""
    console.print(f"[green]Starting gateway[/green] [{mode} mode] at {host}:{port}")
    try:
        from hybrid_migration.gateway import HybridGateway
        gw = HybridGateway(host=host, port=port, mode=mode)
        gw.serve()
    except ImportError as e:
        console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)


# ─────────────────────────────────────────────
# api
# ─────────────────────────────────────────────

@main.group()
def api():
    """REST API server management."""


@api.command("start")
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=8000, show_default=True)
@click.option("--reload", is_flag=True, help="Enable hot-reload (dev mode)")
@click.option("--workers", default=1, show_default=True)
def api_start(host: str, port: int, reload: bool, workers: int):
    """Start the FastAPI REST server."""
    console.print(f"[green]Starting API server[/green] at http://{host}:{port}")
    console.print(f"  [dim]Docs:[/dim] http://{host}:{port}/docs")
    try:
        import uvicorn
        uvicorn.run(
            "spqr_iomt.api.main:app",
            host=host,
            port=port,
            reload=reload,
            workers=1 if reload else workers,
        )
    except ImportError:
        console.print("[red]uvicorn not installed.[/red] Run: pip install spqr-iomt[api]")
        sys.exit(1)


if __name__ == "__main__":
    main()
