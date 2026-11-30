"""Saving run results and recording the hardware they ran on."""
from __future__ import annotations

import json
import os
import platform
from importlib import metadata
from pathlib import Path


def environment_info() -> dict:
    """Software and hardware details. Training time depends on these, so the report must state them."""
    info = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
    }
    for package in ("torch", "torchvision", "flwr", "ray"):
        try:
            info[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            info[package] = None
    try:
        import torch
        info["cuda_available"] = torch.cuda.is_available()
        info["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except ImportError:
        pass
    return info


def save_json(path: str | Path, payload: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2))


def load_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text())
