"""Training and evaluation loops shared by centralized and federated runs.

Using the SAME functions on both sides means any difference in the results
comes from where the data lives and how models are combined, not from
differences in the training code.
"""
from __future__ import annotations

import random

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader


def set_seed(seed: int) -> None:
    """Seed every random number generator we use, so runs are repeatable."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def train_epochs(model: nn.Module, loader: DataLoader, epochs: int, device: torch.device,
                 lr: float, momentum: float, proximal_mu: float = 0.0,
                 optimizer: torch.optim.Optimizer | None = None) -> float:
    """Train ``model`` for ``epochs`` passes over ``loader``.

    proximal_mu > 0 turns this into a FedProx client update (Li et al., 2020):
    the loss gets an extra term (mu / 2) * ||w - w_global||^2 that pulls the
    local weights w back towards the global weights w_global received at the
    start of the round. This limits "client drift" on non-IID data.

    A federated client passes no optimizer, so a fresh SGD optimizer is built
    every round (as in standard FedAvg). The centralized baseline passes one
    optimizer that it keeps for the whole run.

    Returns the average cross-entropy loss over all samples seen. The proximal
    term is left out of the reported number, so FedAvg and FedProx losses can
    be compared directly.
    """
    model.to(device)
    model.train()
    criterion = nn.CrossEntropyLoss()
    if optimizer is None:
        optimizer = torch.optim.SGD(model.parameters(), lr=lr, momentum=momentum)

    # Snapshot of the global weights, needed only for the FedProx term.
    global_params = None
    if proximal_mu > 0:
        global_params = [p.detach().clone() for p in model.parameters()]

    total_loss, total_samples = 0.0, 0
    for _ in range(epochs):
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            ce_loss = criterion(model(images), labels)
            loss = ce_loss
            if global_params is not None:
                proximal_term = sum(torch.sum((w - w_g) ** 2)
                                    for w, w_g in zip(model.parameters(), global_params))
                loss = ce_loss + (proximal_mu / 2.0) * proximal_term
            loss.backward()
            optimizer.step()
            total_loss += ce_loss.item() * labels.size(0)
            total_samples += labels.size(0)
    return total_loss / max(total_samples, 1)


@torch.no_grad()
def evaluate(model: nn.Module, loader: DataLoader, device: torch.device) -> tuple[float, float]:
    """Return (average loss, accuracy) of ``model`` on ``loader``."""
    model.to(device)
    model.eval()
    criterion = nn.CrossEntropyLoss(reduction="sum")
    loss_sum, correct, total = 0.0, 0, 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        loss_sum += criterion(outputs, labels).item()
        correct += (outputs.argmax(dim=1) == labels).sum().item()
        total += labels.size(0)
    return loss_sum / max(total, 1), correct / max(total, 1)
