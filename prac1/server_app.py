"""Flower ServerApp: the CLOUD aggregator.

The server never sees any training images. Each round it sends the global
model to the clients, collects their updated weights, and averages them
(FedAvg or FedProx). After every round it scores the new global model on the
held-out CIFAR-10 test set and logs how many bytes crossed the network.
"""
from __future__ import annotations

import time
from dataclasses import asdict
from pathlib import Path

import torch

try:
    from flwr.app import ArrayRecord, ConfigRecord, Context, MetricRecord
except ImportError:  # older Flower
    from flwr.common import ArrayRecord, ConfigRecord, Context, MetricRecord
try:
    from flwr.serverapp import Grid, ServerApp
except ImportError:  # older Flower
    from flwr.server import Grid, ServerApp
from flwr.serverapp.strategy import FedAvg, FedProx

from prac1.comm import arrayrecord_nbytes, raw_dataset_bytes, to_mb
from prac1.config import (BATCH_SIZE, EVAL_BATCH_SIZE, LEARNING_RATE, MOMENTUM, SEED, Budget,
                          Experiment)
from prac1.data import partition_sizes, test_loader
from prac1.model import CifarCNN, count_parameters
from prac1.results_io import environment_info, save_json
from prac1.training import evaluate, get_device, set_seed


class CommTracking:
    """Mixin that measures communication and time for each round.

    It wraps the strategy's own methods, so the averaging logic is untouched:
      configure_train  -> bytes of global weights SENT to clients (download)
      aggregate_train  -> bytes of updated weights RECEIVED (upload) and time
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.round_log: dict[int, dict] = {}

    def _entry(self, server_round: int) -> dict:
        return self.round_log.setdefault(server_round, {
            "down_bytes": 0, "up_bytes": 0, "eval_down_bytes": 0,
            "clients_sent": 0, "clients_replied": 0,
            "train_start": None, "train_end": None,
            "max_client_train_s": 0.0, "sum_client_train_s": 0.0,
        })

    def configure_train(self, server_round, arrays, config, grid):
        entry = self._entry(server_round)
        entry["train_start"] = time.perf_counter()
        messages = list(super().configure_train(server_round, arrays, config, grid))
        entry["clients_sent"] = len(messages)
        # Every client receives its own copy of the global model.
        entry["down_bytes"] += sum(arrayrecord_nbytes(m.content[self.arrayrecord_key])
                                   for m in messages)
        return messages

    def aggregate_train(self, server_round, replies):
        replies = list(replies)
        entry = self._entry(server_round)
        ok = [m for m in replies if not m.has_error()]
        entry["clients_replied"] = len(ok)
        entry["up_bytes"] += sum(arrayrecord_nbytes(m.content[self.arrayrecord_key]) for m in ok)
        # Each client reports how long its local training took.
        client_times = []
        for m in ok:
            try:
                client_times.append(float(m.content["metrics"]["client_train_time_s"]))
            except (KeyError, TypeError):
                pass
        if client_times:
            entry["max_client_train_s"] = max(client_times)
            entry["sum_client_train_s"] = sum(client_times)
        result = super().aggregate_train(server_round, replies)   # the actual FedAvg averaging
        entry["train_end"] = time.perf_counter()
        return result

    def configure_evaluate(self, server_round, arrays, config, grid):
        # FedAvg still samples min_evaluate_nodes clients even when
        # fraction_evaluate is 0, so skip client-side evaluation explicitly:
        # the global model is scored once on the server instead.
        if self.fraction_evaluate == 0.0:
            return []
        messages = list(super().configure_evaluate(server_round, arrays, config, grid))
        self._entry(server_round)["eval_down_bytes"] += sum(
            arrayrecord_nbytes(m.content[self.arrayrecord_key]) for m in messages)
        return messages


class TrackedFedAvg(CommTracking, FedAvg):
    """FedAvg (McMahan et al., 2017) + communication tracking."""


class TrackedFedProx(CommTracking, FedProx):
    """FedProx (Li et al., 2020) + communication tracking.

    On the server, FedProx behaves exactly like FedAvg. It only adds
    "proximal-mu" to the config sent to the clients, which apply the
    proximal term during local training (see training.train_epochs).
    """


def make_strategy(exp: Experiment):
    common = dict(
        fraction_train=1.0,                   # every client trains every round
        fraction_evaluate=0.0,                # no client-side evaluation (see configure_evaluate)
        min_train_nodes=exp.num_clients,
        min_evaluate_nodes=0,
        min_available_nodes=exp.num_clients,  # wait until all simulated clients are up
    )
    if exp.strategy == "fedprox":
        return TrackedFedProx(proximal_mu=exp.proximal_mu, **common)
    if exp.strategy == "fedavg":
        return TrackedFedAvg(**common)
    raise ValueError(f"Unknown strategy '{exp.strategy}'")


def build_server_app(exp: Experiment, budget: Budget, data_dir: str, partition_file: str,
                     result_path: str) -> ServerApp:
    """Create the ServerApp for one federated experiment.

    Built inside a function so each experiment gets its own settings. In
    simulation the ServerApp runs in the main process, so it can write the
    results file directly.
    """
    app = ServerApp()

    @app.main()
    def main(grid: Grid, context: Context) -> None:
        set_seed(SEED)
        device = get_device()

        # Same starting weights as the centralized baseline (same seed, same model).
        global_model = CifarCNN()
        initial_arrays = ArrayRecord(global_model.state_dict())
        model_bytes = arrayrecord_nbytes(initial_arrays)
        strategy = make_strategy(exp)
        test_dl = test_loader(data_dir, EVAL_BATCH_SIZE, budget.test_subset)

        history: list[dict] = []
        eval_seconds = {"total": 0.0}

        def finished_rounds(up_to: int) -> list[dict]:
            return [e for r, e in sorted(strategy.round_log.items())
                    if r <= up_to and e["train_end"] is not None]

        def global_evaluate(server_round: int, arrays: ArrayRecord) -> MetricRecord:
            """Score the global model on the held-out test set (called after every round)."""
            t0 = time.perf_counter()
            model = CifarCNN()
            model.load_state_dict(arrays.to_torch_state_dict())
            loss, acc = evaluate(model, test_dl, device)
            eval_seconds["total"] += time.perf_counter() - t0

            done = finished_rounds(server_round)
            train_s = sum(e["train_end"] - e["train_start"] for e in done)
            comm = sum(e["down_bytes"] + e["up_bytes"] + e["eval_down_bytes"] for e in done)
            history.append({
                "step": server_round,
                "data_passes": server_round * budget.local_epochs,
                "test_accuracy": acc,
                "test_loss": loss,
                "elapsed_train_s": train_s,
                "cumulative_comm_bytes": comm,
            })
            print(f"[{exp.run_id}] round {server_round:>2}/{budget.num_rounds}  "
                  f"test_acc={acc:.4f}  test_loss={loss:.4f}  "
                  f"train_time={train_s:.0f}s  comm={to_mb(comm):.1f} MB")
            return MetricRecord({"test_accuracy": acc, "test_loss": loss})

        # Sent to every client each round (FedProx adds "proximal-mu" to it).
        client_settings = {
            "lr": LEARNING_RATE, "momentum": MOMENTUM, "local-epochs": budget.local_epochs,
            "batch-size": BATCH_SIZE, "seed": SEED,
            "data-dir": data_dir, "partition-file": partition_file,
        }

        t_start = time.perf_counter()
        result = strategy.start(
            grid=grid,
            initial_arrays=initial_arrays,
            num_rounds=budget.num_rounds,
            train_config=ConfigRecord(dict(client_settings)),
            evaluate_config=ConfigRecord(dict(client_settings)),
            evaluate_fn=global_evaluate,
        )
        total_wall = time.perf_counter() - t_start

        # Save the final global model, as in the Flower tutorial.
        out_dir = Path(result_path).parent
        (out_dir / "models").mkdir(parents=True, exist_ok=True)
        torch.save(result.arrays.to_torch_state_dict(), out_dir / "models" / f"{exp.run_id}.pt")

        rounds = []
        for r, e in sorted(strategy.round_log.items()):
            if e["train_end"] is None:
                continue
            rounds.append({
                "round": r,
                "clients_sent": e["clients_sent"],
                "clients_replied": e["clients_replied"],
                "down_bytes": e["down_bytes"],
                "up_bytes": e["up_bytes"],
                "round_train_s": e["train_end"] - e["train_start"],
                "max_client_train_s": e["max_client_train_s"],
                "sum_client_train_s": e["sum_client_train_s"],
            })
        down = sum(r["down_bytes"] for r in rounds)
        up = sum(r["up_bytes"] for r in rounds)
        eval_down = sum(e["eval_down_bytes"] for e in strategy.round_log.values())
        num_train = sum(partition_sizes(partition_file))

        save_json(result_path, {
            "experiment": exp.to_dict(),
            "label": exp.short_label,
            "quick": budget.train_subset is not None,
            "budget": asdict(budget),
            "hyperparameters": {"batch_size": BATCH_SIZE, "lr": LEARNING_RATE,
                                "momentum": MOMENTUM, "seed": SEED,
                                "proximal_mu": exp.proximal_mu},
            "model": {"name": "CifarCNN", "parameters": count_parameters(global_model),
                      "serialized_bytes": model_bytes},
            "num_train_images": num_train,
            "partition_file": partition_file,
            "history": history,
            "rounds": rounds,
            "totals": {
                "final_test_accuracy": history[-1]["test_accuracy"],
                "best_test_accuracy": max(h["test_accuracy"] for h in history),
                # Wall-clock training time on THIS machine (server evaluation excluded).
                "train_time_s": sum(r["round_train_s"] for r in rounds),
                # Estimate if every client had its own device and all trained at once:
                # each round lasts as long as its slowest client.
                "parallel_estimate_s": sum(r["max_client_train_s"] for r in rounds),
                "server_eval_s": eval_seconds["total"],
                "total_wall_s": total_wall,
                "comm_bytes": down + up + eval_down,
                "comm_breakdown": {"download_bytes": down, "upload_bytes": up,
                                   "eval_download_bytes": eval_down},
                "raw_data_upload_bytes_equivalent": raw_dataset_bytes(num_train),
            },
            "environment": environment_info(),
        })
        print(f"[{exp.run_id}] saved results to {result_path}")

    return app
