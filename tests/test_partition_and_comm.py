"""Checks for the parts that need only numpy (no PyTorch / Flower).

    python -m pytest tests          # if pytest is installed
    python tests/test_partition_and_comm.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from prac1.comm import arrayrecord_nbytes, raw_dataset_bytes  # noqa: E402
from prac1.partition import (class_counts, dirichlet_partition,  # noqa: E402
                             heterogeneity_summary, iid_partition)

# Same shape as CIFAR-10's training labels: 10 classes x 5,000 images.
LABELS = np.repeat(np.arange(10), 5000)
np.random.default_rng(0).shuffle(LABELS)


def _assert_exact_cover(parts, n):
    """Every image index is used by exactly one client."""
    joined = np.concatenate(parts)
    assert len(joined) == n
    assert len(np.unique(joined)) == n


def test_iid_equal_sizes_and_cover():
    parts = iid_partition(len(LABELS), 10, seed=42)
    _assert_exact_cover(parts, len(LABELS))
    assert {len(p) for p in parts} == {5000}
    summary = heterogeneity_summary(class_counts(parts, LABELS, 10))
    assert summary["mean_classes_present"] == 10
    assert summary["mean_top_class_share"] < 0.12   # close to the balanced 0.10


def test_dirichlet_cover_min_size_and_determinism():
    a = dirichlet_partition(LABELS, 10, alpha=0.1, seed=42, min_size=10)
    b = dirichlet_partition(LABELS, 10, alpha=0.1, seed=42, min_size=10)
    _assert_exact_cover(a, len(LABELS))
    assert min(len(p) for p in a) >= 10
    assert all(np.array_equal(x, y) for x, y in zip(a, b)), "same seed must give the same split"


def test_smaller_alpha_is_more_skewed():
    def top_share(alpha):
        parts = dirichlet_partition(LABELS, 10, alpha=alpha, seed=42)
        return heterogeneity_summary(class_counts(parts, LABELS, 10))["mean_top_class_share"]
    iid = heterogeneity_summary(class_counts(iid_partition(len(LABELS), 10, 42), LABELS, 10))
    assert iid["mean_top_class_share"] < top_share(0.5) < top_share(0.1)


class _FakeArray:
    def __init__(self, n):
        self.data = b"\x00" * n


class _FakeRecord(dict):
    pass


def test_arrayrecord_nbytes_sums_serialized_payloads():
    record = _FakeRecord(w1=_FakeArray(100), b1=_FakeArray(28))
    assert arrayrecord_nbytes(record) == 128


def test_raw_dataset_bytes():
    assert raw_dataset_bytes(50_000) == 153_650_000   # 50,000 x 3,073 bytes


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
