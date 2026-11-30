"""Split a labelled dataset across simulated edge clients.

This module only needs numpy, so it can be tested without PyTorch or Flower.

Two splits are used in the experiments:

* IID: every client gets a random, equally sized share, so each client's
  class mix looks like the whole dataset's. This is the ideal case FedAvg
  was designed for.
* Dirichlet(alpha): for every class, client shares are drawn from a
  Dirichlet distribution. A large alpha gives near-IID clients. A small
  alpha gives each client only a few dominant classes, which mimics real
  edge devices such as a wearable that only ever sees one user's routine.
  This is the standard way to simulate label heterogeneity in FL papers
  (Hsu et al., 2019; Li et al., 2022).
"""
from __future__ import annotations

import numpy as np


def iid_partition(num_samples: int, num_clients: int, seed: int) -> list[np.ndarray]:
    """Shuffle all sample indices and cut them into equal shares."""
    rng = np.random.default_rng(seed)
    shuffled = rng.permutation(num_samples)
    return [np.sort(part) for part in np.array_split(shuffled, num_clients)]


def dirichlet_partition(labels: np.ndarray, num_clients: int, alpha: float, seed: int,
                        min_size: int = 10, max_attempts: int = 1000) -> list[np.ndarray]:
    """Label-skewed split: per class, client shares ~ Dirichlet(alpha).

    With a small alpha a client can end up with almost no data, which would
    break its training loop. So the whole split is redrawn (with the next
    draws from the same seeded generator, so it stays reproducible) until
    every client holds at least ``min_size`` samples.
    """
    labels = np.asarray(labels)
    if alpha <= 0:
        raise ValueError("alpha must be positive")
    rng = np.random.default_rng(seed)
    classes = np.unique(labels)

    for _ in range(max_attempts):
        client_indices: list[list[int]] = [[] for _ in range(num_clients)]
        for c in classes:
            idx_c = np.flatnonzero(labels == c)
            rng.shuffle(idx_c)
            # Fraction of this class that each client receives.
            shares = rng.dirichlet(np.full(num_clients, alpha))
            # Turn the fractions into cut points along the shuffled indices.
            cut_points = (np.cumsum(shares)[:-1] * len(idx_c)).astype(int)
            for k, chunk in enumerate(np.split(idx_c, cut_points)):
                client_indices[k].extend(chunk.tolist())

        if min(len(ci) for ci in client_indices) >= min_size:
            return [np.sort(np.asarray(ci, dtype=np.int64)) for ci in client_indices]

    raise RuntimeError(
        f"Could not give every client >= {min_size} samples after {max_attempts} "
        f"attempts (alpha={alpha}, clients={num_clients}). Try a larger alpha or "
        f"fewer clients.")


def class_counts(partitions: list[np.ndarray], labels: np.ndarray, num_classes: int) -> np.ndarray:
    """Matrix of shape (clients, classes): how many images of each class each client holds."""
    labels = np.asarray(labels)
    return np.stack([np.bincount(labels[p], minlength=num_classes) for p in partitions])


def heterogeneity_summary(counts: np.ndarray) -> dict:
    """Two easy-to-explain measures of how non-IID a split is.

    * mean_classes_present: on average, how many of the 10 classes a client has
      at least one image of (10 = every class seen; lower = more skewed).
    * mean_top_class_share: on average, what fraction of a client's data comes
      from its single most common class (0.1 = perfectly balanced, 1.0 = one class only).
    """
    counts = np.asarray(counts, dtype=float)
    sizes = counts.sum(axis=1)
    present = (counts > 0).sum(axis=1)
    top_share = counts.max(axis=1) / np.maximum(sizes, 1)
    return {
        "mean_classes_present": float(present.mean()),
        "mean_top_class_share": float(top_share.mean()),
        "min_client_size": int(sizes.min()),
        "max_client_size": int(sizes.max()),
    }
