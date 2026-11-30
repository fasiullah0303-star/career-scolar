"""CIFAR-10 loading, client splits and data loaders.

CIFAR-10 (Krizhevsky, 2009): 60,000 colour images of 32x32 pixels in 10
classes, split into 50,000 training and 10,000 test images.

* Every client trains on its own slice of the 50,000 training images.
* The global model (federated) and the baseline (centralized) are both
  scored on the same 10,000 test images, which no client ever trains on.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

import numpy as np
import torch
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms

from prac1.config import MIN_PARTITION_SIZE, NUM_CLASSES, SEED, Budget, Experiment
from prac1.partition import class_counts, dirichlet_partition, heterogeneity_summary, iid_partition

# Per-channel mean and standard deviation of the CIFAR-10 training images.
CIFAR10_MEAN = (0.4914, 0.4822, 0.4465)
CIFAR10_STD = (0.2470, 0.2435, 0.2616)


def _transform(augment: bool) -> transforms.Compose:
    """Training images get light augmentation (random crop + flip); test images do not."""
    steps = []
    if augment:
        steps += [transforms.RandomCrop(32, padding=4), transforms.RandomHorizontalFlip()]
    steps += [transforms.ToTensor(), transforms.Normalize(CIFAR10_MEAN, CIFAR10_STD)]
    return transforms.Compose(steps)


def download_cifar10(data_dir: str) -> None:
    """Download CIFAR-10 once, before any client starts (clients never download)."""
    datasets.CIFAR10(root=data_dir, train=True, download=True)
    datasets.CIFAR10(root=data_dir, train=False, download=True)


@lru_cache(maxsize=4)
def load_cifar10(data_dir: str, train: bool, augment: bool) -> datasets.CIFAR10:
    """Load a CIFAR-10 split from disk.

    Cached, so a simulated client process reads the files only once and then
    reuses them in every later round (the same idea as the official Flower
    tutorial's global FederatedDataset).
    """
    return datasets.CIFAR10(root=data_dir, train=train, download=False,
                            transform=_transform(augment))


def train_labels(data_dir: str) -> np.ndarray:
    return np.asarray(load_cifar10(data_dir, True, False).targets, dtype=np.int64)


# ---------------------------------------------------------------------------
# Client splits
# ---------------------------------------------------------------------------
def prepare_partition_file(exp: Experiment, budget: Budget, data_dir: str, results_dir: str) -> str:
    """Create (deterministically) the client split for ``exp`` and save it.

    Saves two files in <results_dir>/partitions/:
      <tag>.npz   the training-image indices of every client (read by the clients)
      <tag>.json  class counts per client + heterogeneity summary (for the report)
    Returns the absolute path of the .npz file.
    """
    out_dir = Path(results_dir) / "partitions"
    out_dir.mkdir(parents=True, exist_ok=True)
    npz_path = out_dir / f"{exp.partition_tag}.npz"

    labels = train_labels(data_dir)
    if budget.train_subset:
        labels = labels[:budget.train_subset]

    if exp.partition == "iid":
        parts = iid_partition(len(labels), exp.num_clients, SEED)
    elif exp.partition == "dirichlet":
        parts = dirichlet_partition(labels, exp.num_clients, exp.alpha, SEED,
                                    min_size=MIN_PARTITION_SIZE)
    else:
        raise ValueError(f"{exp.run_id} is not a federated experiment")

    np.savez_compressed(npz_path, **{f"client_{k}": p for k, p in enumerate(parts)})

    counts = class_counts(parts, labels, NUM_CLASSES)
    info = {
        "tag": exp.partition_tag,
        "partition": exp.partition,
        "alpha": exp.alpha,
        "num_clients": exp.num_clients,
        "client_sizes": [int(len(p)) for p in parts],
        "class_counts": counts.tolist(),
        "summary": heterogeneity_summary(counts),
    }
    (out_dir / f"{exp.partition_tag}.json").write_text(json.dumps(info, indent=2))
    return str(npz_path.resolve())


@lru_cache(maxsize=8)
def _load_partition_file(path: str) -> dict:
    with np.load(path) as f:
        return {key: f[key] for key in f.files}


def client_indices(partition_file: str, client_id: int) -> np.ndarray:
    return _load_partition_file(partition_file)[f"client_{client_id}"]


def partition_sizes(partition_file: str) -> list[int]:
    """Number of training images held by each client in a saved split."""
    return [int(len(v)) for v in _load_partition_file(partition_file).values()]


# ---------------------------------------------------------------------------
# Data loaders
# ---------------------------------------------------------------------------
def client_loader(data_dir: str, partition_file: str, client_id: int, batch_size: int,
                  train: bool = True) -> DataLoader:
    """Loader over ONE client's private slice of the training set.

    num_workers=0 because each simulated client already runs in its own
    process; extra worker processes inside it only add overhead.
    """
    dataset = load_cifar10(data_dir, True, augment=train)
    indices = client_indices(partition_file, client_id).tolist()
    return DataLoader(Subset(dataset, indices), batch_size=batch_size, shuffle=train, num_workers=0)


def central_train_loader(data_dir: str, batch_size: int, subset: Optional[int] = None,
                         num_workers: int = 2) -> DataLoader:
    """Loader over the WHOLE (pooled) training set, as the cloud would see it."""
    dataset = load_cifar10(data_dir, True, augment=True)
    if subset:
        dataset = Subset(dataset, list(range(subset)))
    return DataLoader(dataset, batch_size=batch_size, shuffle=True, num_workers=num_workers,
                      pin_memory=torch.cuda.is_available())


def test_loader(data_dir: str, batch_size: int, subset: Optional[int] = None) -> DataLoader:
    """Loader over the held-out test set used to score every model."""
    dataset = load_cifar10(data_dir, False, augment=False)
    if subset:
        dataset = Subset(dataset, list(range(subset)))
    return DataLoader(dataset, batch_size=batch_size, shuffle=False, num_workers=0)
