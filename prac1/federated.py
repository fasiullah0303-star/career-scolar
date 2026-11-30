"""Run ONE federated experiment (E1-E5) with Flower's Simulation Runtime.

Each simulated client runs as a separate process (managed by Ray), so the
clients really are isolated: a client can only read its own slice of the data.

Run on its own:
    python -m prac1.federated --run E4            # full run
    python -m prac1.federated --run E4 --quick    # pipeline check only
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _let_client_processes_import_this_project() -> None:
    """Simulated clients run in separate Ray worker processes, which must be able
    to `import prac1`. Ray workers inherit this process's environment, so adding
    the project folder to PYTHONPATH before the simulation starts is enough."""
    current = os.environ.get("PYTHONPATH", "")
    paths = [p for p in current.split(os.pathsep) if p]
    if str(PROJECT_ROOT) not in paths:
        os.environ["PYTHONPATH"] = os.pathsep.join([str(PROJECT_ROOT), *paths])
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))


def run(run_id: str, quick: bool, data_dir: str, results_dir: str,
        cpus_per_client: float = 1.0, gpus_per_client: float | None = None) -> Path:
    _let_client_processes_import_this_project()

    import torch
    from flwr.simulation import run_simulation

    from prac1.client_app import app as client_app
    from prac1.config import get_budget, get_experiment
    from prac1.data import download_cifar10, prepare_partition_file
    from prac1.results_io import load_json, save_json
    from prac1.server_app import build_server_app

    exp = get_experiment(run_id)
    if exp.approach != "federated":
        raise SystemExit(f"{run_id} is not a federated experiment (use prac1.centralized)")
    budget = get_budget(quick)

    download_cifar10(data_dir)
    partition_file = prepare_partition_file(exp, budget, data_dir, results_dir)
    result_path = Path(results_dir) / f"{exp.run_id}.json"
    if result_path.exists():
        result_path.unlink()   # never mix up an old result with this run

    if gpus_per_client is None:
        # On a GPU, let 5 clients share it at once; on CPU, use no GPU.
        gpus_per_client = 0.2 if torch.cuda.is_available() else 0.0
    backend_config = {"client_resources": {"num_cpus": cpus_per_client,
                                           "num_gpus": gpus_per_client}}

    print(f"[{exp.run_id}] {exp.short_label}: {budget.num_rounds} rounds x "
          f"{budget.local_epochs} local epochs")
    server_app = build_server_app(exp, budget, data_dir, partition_file, str(result_path))

    t0 = time.perf_counter()
    run_simulation(
        server_app=server_app,
        client_app=client_app,
        num_supernodes=exp.num_clients,     # one SuperNode = one simulated edge device
        backend_config=backend_config,
    )
    simulation_wall = time.perf_counter() - t0

    if not result_path.exists():
        raise SystemExit(f"[{exp.run_id}] the simulation finished without saving results; "
                         f"scroll up for the error from the ServerApp or a client.")
    # Add the time including simulation start-up (Ray, client processes).
    result = load_json(result_path)
    result["totals"]["simulation_wall_s"] = simulation_wall
    save_json(result_path, result)
    return result_path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", required=True, help="experiment id: E1, E2, E3, E4 or E5")
    parser.add_argument("--quick", action="store_true", help="tiny run to check the pipeline")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--results-dir", default="results")
    parser.add_argument("--cpus-per-client", type=float, default=1.0)
    parser.add_argument("--gpus-per-client", type=float, default=None,
                        help="fraction of a GPU per client (default 0.2 if a GPU exists)")
    args = parser.parse_args(argv)
    run(args.run, args.quick, str(Path(args.data_dir).resolve()),
        str(Path(args.results_dir).resolve()), args.cpus_per_client, args.gpus_per_client)


if __name__ == "__main__":
    main()
