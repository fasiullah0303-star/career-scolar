"""Flower ClientApp: one simulated EDGE DEVICE.

Each simulated client (a Flower "SuperNode") owns one private slice of the
training images. Every round it:
  1. receives the current global model weights from the server,
  2. trains them locally on its own images only,
  3. sends back ONLY the updated weights and a few metrics, never the images.

Written for Flower's Message API (Flower 1.2x/1.3x), the same API used by the
tutorial linked in the assessment brief.
"""
from __future__ import annotations

import time

# Flower moved these classes between packages across versions; try the current
# location first, then the older one.
try:
    from flwr.app import ArrayRecord, Context, Message, MetricRecord, RecordDict
except ImportError:  # older Flower
    from flwr.common import ArrayRecord, Context, Message, MetricRecord, RecordDict
try:
    from flwr.clientapp import ClientApp
except ImportError:  # older Flower
    from flwr.client import ClientApp

from prac1.data import client_loader
from prac1.model import CifarCNN
from prac1.training import evaluate, get_device, set_seed, train_epochs

app = ClientApp()


@app.train()
def train(msg: Message, context: Context) -> Message:
    """One round of local training on this client's private data."""
    # Settings sent by the server (see server_app.py). FedProx also adds "proximal-mu".
    config = msg.content["config"]
    # Which slice of the data this simulated device owns (0 .. num_clients-1).
    partition_id = int(context.node_config["partition-id"])
    server_round = int(config.get("server-round", 0))
    set_seed(int(config["seed"]) + 1000 * server_round + partition_id)

    # 1. Start from the global model the server just sent.
    device = get_device()
    model = CifarCNN()
    model.load_state_dict(msg.content["arrays"].to_torch_state_dict())

    # 2. Train locally. The images never leave this function.
    loader = client_loader(str(config["data-dir"]), str(config["partition-file"]),
                           partition_id, int(config["batch-size"]), train=True)
    proximal_mu = float(config.get("proximal-mu", 0.0))   # 0.0 = plain FedAvg
    t0 = time.perf_counter()
    train_loss = train_epochs(model, loader, epochs=int(config["local-epochs"]), device=device,
                              lr=float(config["lr"]), momentum=float(config["momentum"]),
                              proximal_mu=proximal_mu)
    client_train_time = time.perf_counter() - t0

    # 3. Reply with the updated weights and metrics only.
    model.to("cpu")
    metrics = MetricRecord({
        "train_loss": train_loss,
        "client_train_time_s": client_train_time,
        # FedAvg weights each client's update by its number of training examples.
        "num-examples": len(loader.dataset),
    })
    content = RecordDict({"arrays": ArrayRecord(model.state_dict()), "metrics": metrics})
    return Message(content=content, reply_to=msg)


@app.evaluate()
def evaluate_local(msg: Message, context: Context) -> Message:
    """Score the global model on this client's own data.

    Not used in our experiments: we set fraction_evaluate = 0 and score the
    global model once on the server's held-out test set instead, so client
    evaluation adds no extra communication. Kept so the ClientApp is complete.
    """
    config = msg.content["config"]
    partition_id = int(context.node_config["partition-id"])
    device = get_device()
    model = CifarCNN()
    model.load_state_dict(msg.content["arrays"].to_torch_state_dict())
    loader = client_loader(str(config["data-dir"]), str(config["partition-file"]),
                           partition_id, int(config["batch-size"]), train=False)
    loss, accuracy = evaluate(model, loader, device)
    metrics = MetricRecord({"eval_loss": loss, "eval_acc": accuracy,
                            "num-examples": len(loader.dataset)})
    return Message(content=RecordDict({"metrics": metrics}), reply_to=msg)
