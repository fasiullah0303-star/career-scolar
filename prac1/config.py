"""Experiment settings for CMP7000 PRAC1.

Every hyperparameter lives in this one file, so the centralized baseline and
all federated runs share the same model, optimiser and training budget. That
shared budget is what makes the comparison between them fair.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional

# ---------------------------------------------------------------------------
# Shared hyperparameters (used by BOTH centralized and federated training)
# ---------------------------------------------------------------------------
SEED = 42                 # fixed seed so every run is repeatable
BATCH_SIZE = 64           # mini-batch size for local (client) and central training
LEARNING_RATE = 0.01      # SGD learning rate
MOMENTUM = 0.9            # SGD momentum
EVAL_BATCH_SIZE = 256     # evaluation needs no gradients, so larger batches are fine

# Training budget.
# In every federated round, EVERY client trains LOCAL_EPOCHS epochs on its own
# share of the data, so one round = LOCAL_EPOCHS passes over the whole training
# set. The centralized baseline gets the same number of passes, so neither
# approach is given more computation than the other.
NUM_ROUNDS = 20
LOCAL_EPOCHS = 2
CENTRAL_EPOCHS = NUM_ROUNDS * LOCAL_EPOCHS  # = 40 passes over the data

FEDPROX_MU = 0.01         # strength of the FedProx proximal term (mu)
MIN_PARTITION_SIZE = 10   # a Dirichlet split is redrawn until every client has at least this many images

NUM_CLASSES = 10
# Size of one CIFAR-10 image in the dataset's binary format:
# 32 x 32 pixels x 3 colour channels (1 byte each) + 1 label byte.
BYTES_PER_CIFAR_RECORD = 32 * 32 * 3 + 1


@dataclass(frozen=True)
class Budget:
    """How much training a run does, and how much data it uses."""

    num_rounds: int                 # federated rounds
    local_epochs: int               # local epochs per client per round
    central_epochs: int             # epochs for the centralized baseline
    train_subset: Optional[int]     # None = all 50,000 training images
    test_subset: Optional[int]      # None = all 10,000 test images


FULL_BUDGET = Budget(NUM_ROUNDS, LOCAL_EPOCHS, CENTRAL_EPOCHS, None, None)

# --quick: runs in a few minutes on a laptop CPU. Use it ONLY to check that the
# pipeline works end to end; its numbers are not meaningful results.
QUICK_BUDGET = Budget(num_rounds=2, local_epochs=1, central_epochs=2,
                      train_subset=5_000, test_subset=1_000)


def get_budget(quick: bool) -> Budget:
    return QUICK_BUDGET if quick else FULL_BUDGET


@dataclass(frozen=True)
class Experiment:
    """One row of the experiment design table in the report (Section II-D)."""

    run_id: str
    approach: str               # "centralized" or "federated"
    num_clients: int            # 1 for the centralized baseline (one cloud server)
    partition: str              # "pooled", "iid" or "dirichlet"
    alpha: Optional[float]      # Dirichlet concentration; None when not used
    strategy: str               # "sgd", "fedavg" or "fedprox"
    proximal_mu: float = 0.0    # only used by FedProx
    purpose: str = ""

    @property
    def partition_label(self) -> str:
        if self.partition == "iid":
            return "IID"
        if self.partition == "dirichlet":
            return f"Dirichlet α={self.alpha}"
        return "All data pooled"

    @property
    def strategy_label(self) -> str:
        if self.strategy == "fedprox":
            return f"FedProx (μ={self.proximal_mu})"
        return {"fedavg": "FedAvg", "sgd": "SGD"}[self.strategy]

    @property
    def short_label(self) -> str:
        """Label used in plot legends, e.g. 'E4 FedAvg, Dirichlet α=0.1, 10 clients'."""
        if self.approach == "centralized":
            return f"{self.run_id} Centralized"
        return (f"{self.run_id} {self.strategy_label}, {self.partition_label}, "
                f"{self.num_clients} clients")

    @property
    def partition_tag(self) -> str:
        """File name (without extension) of the saved client split."""
        if self.partition == "iid":
            return f"iid_{self.num_clients}clients"
        if self.partition == "dirichlet":
            return f"dirichlet_a{self.alpha}_{self.num_clients}clients"
        return "pooled"

    def to_dict(self) -> dict:
        return asdict(self)


EXPERIMENTS = [
    Experiment("E0", "centralized", 1, "pooled", None, "sgd",
               purpose="Centralized cloud baseline"),
    Experiment("E1", "federated", 10, "iid", None, "fedavg",
               purpose="H1: federated vs centralized on IID data"),
    Experiment("E2", "federated", 5, "iid", None, "fedavg",
               purpose="Effect of the number of clients"),
    Experiment("E3", "federated", 10, "dirichlet", 0.5, "fedavg",
               purpose="H2: moderate heterogeneity"),
    Experiment("E4", "federated", 10, "dirichlet", 0.1, "fedavg",
               purpose="H2: severe heterogeneity"),
    Experiment("E5", "federated", 10, "dirichlet", 0.1, "fedprox", proximal_mu=FEDPROX_MU,
               purpose="H3: FedProx under severe heterogeneity"),
]


def get_experiment(run_id: str) -> Experiment:
    for exp in EXPERIMENTS:
        if exp.run_id == run_id:
            return exp
    known = ", ".join(e.run_id for e in EXPERIMENTS)
    raise KeyError(f"Unknown run '{run_id}'. Known runs: {known}")
