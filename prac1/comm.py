"""Measuring communication cost.

In federated learning the only things that cross the network are model
weights: the server sends the global model to each client (download), and each
client sends its updated model back (upload). We measure the size of those
weights in the exact form Flower sends them.

The centralized approach instead moves the raw training data to the cloud
once, so its cost is the size of the dataset itself.
"""
from __future__ import annotations

from prac1.config import BYTES_PER_CIFAR_RECORD


def arrayrecord_nbytes(record) -> int:
    """Bytes of model weights carried by one Flower ``ArrayRecord``.

    Each ``Array`` inside the record already holds its tensor serialised to
    bytes (``Array.data``). That byte string is the payload that travels to or
    from a client, so we add up its length. If a future Flower version stores
    arrays differently, we fall back to the raw size of the numpy arrays.
    """
    try:
        sizes = [len(array.data) for array in record.values()]
        if sizes:
            return int(sum(sizes))
    except (AttributeError, TypeError):
        pass
    return int(sum(a.nbytes for a in record.to_numpy_ndarrays()))


def raw_dataset_bytes(num_images: int) -> int:
    """Bytes needed to upload ``num_images`` CIFAR-10 images (with labels) to the cloud."""
    return num_images * BYTES_PER_CIFAR_RECORD


def to_mb(num_bytes: float) -> float:
    """Bytes -> megabytes (decimal, 1 MB = 1,000,000 bytes)."""
    return num_bytes / 1e6
