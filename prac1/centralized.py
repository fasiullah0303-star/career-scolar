"""E0: centralized (cloud) baseline.

Models the traditional pipeline: every edge device uploads its raw images to
the cloud, the cloud pools them into one dataset and trains one CNN.

Run on its own:
    python -m prac1.centralized            # full run (40 epochs)
    python -m prac1.centralized --quick    # pipeline check only
"""
from __future__ import annotations

import argparse
import time
from dataclasses import asdict
from pathlib import Path

import torch

from prac1.comm import raw_dataset_bytes, to_mb
from prac1.config import (BATCH_SIZE, EVAL_BATCH_SIZE, LEARNING_RATE, MOMENTUM, SEED,
                          get_budget, get_experiment)
from prac1.data import central_train_loader, download_cifar10, test_loader
from prac1.model import CifarCNN, count_parameters
from prac1.results_io import environment_info, save_json
from prac1.training import evaluate, get_device, set_seed, train_epochs


def run(quick: bool, data_dir: str, results_dir: str, num_workers: int = 2) -> dict:
    exp = get_experiment("E0")
    budget = get_budget(quick)
    set_seed(SEED)
    device = get_device()
    print(f"[E0] Centralized baseline on {device}, {budget.central_epochs} epochs")

    download_cifar10(data_dir)
    train_dl = central_train_loader(data_dir, BATCH_SIZE, budget.train_subset, num_workers)
    test_dl = test_loader(data_dir, EVAL_BATCH_SIZE, budget.test_subset)
    num_train = len(train_dl.dataset)

    model = CifarCNN().to(device)
    # One optimizer for the whole run: the cloud trains continuously, so its
    # momentum carries over between epochs (unlike FL clients, which restart each round).
    optimizer = torch.optim.SGD(model.parameters(), lr=LEARNING_RATE, momentum=MOMENTUM)

    # Communication: the cloud needs every raw image once, before training starts.
    upload_bytes = raw_dataset_bytes(num_train)

    history = []
    train_time = 0.0
    t_start = time.perf_counter()

    # Epoch 0 = the untrained model, matching round 0 of the federated runs.
    loss, acc = evaluate(model, test_dl, device)
    history.append({"step": 0, "data_passes": 0, "test_accuracy": acc, "test_loss": loss,
                     "train_loss": None, "elapsed_train_s": 0.0,
                     "cumulative_comm_bytes": upload_bytes})

    for epoch in range(1, budget.central_epochs + 1):
        t0 = time.perf_counter()
        train_loss = train_epochs(model, train_dl, epochs=1, device=device, lr=LEARNING_RATE,
                                  momentum=MOMENTUM, optimizer=optimizer)
        train_time += time.perf_counter() - t0   # evaluation time is NOT counted as training

        loss, acc = evaluate(model, test_dl, device)
        history.append({"step": epoch, "data_passes": epoch, "test_accuracy": acc,
                        "test_loss": loss, "train_loss": train_loss,
                        "elapsed_train_s": train_time, "cumulative_comm_bytes": upload_bytes})
        print(f"[E0] epoch {epoch:>2}/{budget.central_epochs}  test_acc={acc:.4f}  "
              f"test_loss={loss:.4f}  train_loss={train_loss:.4f}  train_time={train_time:.0f}s")

    total_wall = time.perf_counter() - t_start

    results_path = Path(results_dir)
    models_dir = results_path / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), models_dir / "E0.pt")

    result = {
        "experiment": exp.to_dict(),
        "label": exp.short_label,
        "quick": quick,
        "budget": asdict(budget),
        "hyperparameters": {"batch_size": BATCH_SIZE, "lr": LEARNING_RATE,
                            "momentum": MOMENTUM, "seed": SEED},
        "model": {"name": "CifarCNN", "parameters": count_parameters(model)},
        "num_train_images": num_train,
        "history": history,
        "totals": {
            "final_test_accuracy": history[-1]["test_accuracy"],
            "best_test_accuracy": max(h["test_accuracy"] for h in history),
            "train_time_s": train_time,
            "total_wall_s": total_wall,
            "comm_bytes": upload_bytes,
            "comm_breakdown": {"raw_data_upload_bytes": upload_bytes},
        },
        "environment": environment_info(),
    }
    save_json(results_path / "E0.json", result)
    print(f"[E0] done: final accuracy {acc:.4f}, training time {train_time:.0f}s, "
          f"raw-data upload {to_mb(upload_bytes):.1f} MB")
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="tiny run to check the pipeline")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--results-dir", default="results")
    parser.add_argument("--num-workers", type=int, default=2,
                        help="data-loading worker processes (use 0 on Windows)")
    args = parser.parse_args(argv)
    run(args.quick, str(Path(args.data_dir).resolve()), str(Path(args.results_dir).resolve()),
        args.num_workers)


if __name__ == "__main__":
    main()
