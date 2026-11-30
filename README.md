# CMP7000 PRAC1: Federated vs. Centralized Learning at the Edge

This prototype trains the same CNN on CIFAR-10 in two ways:

* **Centralized (E0):** all images are pooled in the "cloud" and one model is trained, as in a traditional pipeline.
* **Federated (E1–E5):** 5 or 10 simulated edge clients each train on their own private slice. Only model weights travel to a Flower server, which averages them (FedAvg or FedProx).

It then compares the two on **test accuracy**, **training time** and **communication cost**, and varies **client data heterogeneity** (IID vs. Dirichlet α = 0.5 and α = 0.1). This is the limitation identified in our WRIT1 survey.

| Run | Approach | Clients | Data split | Strategy | Tests |
|---|---|---|---|---|---|
| E0 | Centralized | 1 cloud server | all data pooled | SGD | baseline |
| E1 | Federated | 10 | IID | FedAvg | H1 |
| E2 | Federated | 5 | IID | FedAvg | client count |
| E3 | Federated | 10 | Dirichlet α = 0.5 | FedAvg | H2 |
| E4 | Federated | 10 | Dirichlet α = 0.1 | FedAvg | H2 |
| E5 | Federated | 10 | Dirichlet α = 0.1 | FedProx (μ = 0.01) | H3 |

Every run gets the same budget: **40 passes over the training data**. That is 40 epochs centrally, or 20 rounds × 2 local epochs in FL.

## Project structure

```
run_experiments.py      Runs E0–E5 one after another, then builds tables and figures
requirements.txt
PRAC1_colab.ipynb       The same steps as a Google Colab notebook
prac1/
  config.py             ALL hyperparameters and the experiment table (edit here)
  model.py              The CNN (188,810 parameters)
  partition.py          IID and Dirichlet client splits (numpy only)
  data.py               CIFAR-10 loading, saving client splits, data loaders
  training.py           Shared train / evaluate loops (incl. the FedProx proximal term)
  comm.py               Measures bytes sent and received
  centralized.py        E0: centralized baseline
  client_app.py         Flower ClientApp: one simulated edge device
  server_app.py         Flower ServerApp: cloud aggregator + communication/time tracking
  federated.py          Runs one federated experiment with Flower's Simulation Runtime
  compare.py            Results -> summary.csv, summary.md, figures
  results_io.py         Saves results and hardware info
tests/
  test_partition_and_comm.py   Checks the split and byte-counting logic
```

## How to run

### Option A: Google Colab (recommended)

Open `PRAC1_colab.ipynb` in Colab, choose *Runtime → Change runtime type → T4 GPU*, and run the cells in order.

### Option B: your own computer (Linux, macOS, or Windows via WSL)

Flower's simulation runtime uses Ray, which works best on Linux or macOS. On Windows, use WSL or Colab.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_experiments.py --quick     # 1. pipeline check, a few minutes (results NOT meaningful)
python run_experiments.py             # 2. the real experiments
python run_experiments.py --runs E4 E5   # (or only some runs)
```

Run a single experiment directly:

```bash
python -m prac1.centralized
python -m prac1.federated --run E3
python -m prac1.compare --results-dir results   # rebuild tables/figures only
```

The first run downloads CIFAR-10 (about 170 MB) into `data/`.

## What you get in `results/`

| File | Use in the report |
|---|---|
| `summary.md` / `summary.csv` | Results table and an automatic first check of H1–H4 |
| `fig_accuracy.png` | Test accuracy vs. passes over the data, all runs |
| `fig_communication.png` | Data moved per run vs. the raw-data upload |
| `fig_training_time.png` | Measured time, plus an estimate if every client had its own device |
| `fig_partitions.png` | Class mix of every client for IID, α = 0.5 and α = 0.1 |
| `E*.json` | Full per-round logs and the hardware/software used |
| `partitions/*.json` | Client sizes and class counts of each split |
| `models/E*.pt` | Final trained weights |

## How each metric is measured

* **Accuracy:** the final global model (FL) and the baseline (centralized) are scored on the same held-out 10,000 CIFAR-10 test images, which no client trains on.
* **Training time:** wall-clock seconds spent training, excluding test-set evaluation. In FL this is the time from sending the global model to finishing aggregation, summed over rounds. Simulated clients share one machine, so `compare.py` also reports an estimate where each round lasts only as long as its slowest client, as if every client had its own device.
* **Communication cost:**
  * FL: the exact byte size of the model weights Flower sends to each client and receives back, every round (see `CommTracking` in `server_app.py`).
  * Centralized: the size of uploading the raw training images once (50,000 × 3,073 bytes ≈ 153.7 MB).
* **Privacy:** discussed in the report. Raw images never leave a client in FL, but weight updates can still leak information.

## Changing settings

Edit `prac1/config.py`, for example `NUM_ROUNDS`, `LOCAL_EPOCHS`, `FEDPROX_MU`, or add a row to `EXPERIMENTS`.

## Flower version

The code uses Flower's Message API (`ClientApp`/`ServerApp`, `ArrayRecord`, `flwr.serverapp.strategy.FedAvg`/`FedProx`). This is the API of the Flower PyTorch tutorial linked in the assessment brief (Flower 1.30). If a newer Flower release breaks something, install that version:

```bash
pip install "flwr[simulation]==1.30.*"
```

## Troubleshooting

* **`ModuleNotFoundError: prac1` inside a client:** run commands from this folder. `federated.py` adds the folder to `PYTHONPATH` so the client processes can import it.
* **Runs very slowly on CPU:** check everything with `--quick` first, then use Colab's GPU for the real runs.
* **Out of memory on GPU:** lower the number of clients sharing the GPU, e.g. `python -m prac1.federated --run E1 --gpus-per-client 0.5`.

## AI use

Parts of this code were drafted with an AI assistant and then reviewed, run and edited by the team. See the AI acknowledgement statement in the report.
