"""The CNN used by every experiment (centralized and federated).

A small three-block CNN: big enough to reach a sensible accuracy on CIFAR-10,
small enough to train on a laptop CPU or a free Colab GPU, and small enough
that sending it to 10 clients every round is realistic for edge devices.

Parameter count (see count_parameters):
  conv1   3 -> 32, 3x3     896
  conv2  32 -> 64, 3x3     18,496
  conv3  64 -> 64, 3x3     36,928
  fc1    1024 -> 128       131,200
  fc2     128 -> 10        1,290
  total                    188,810 parameters  (~0.76 MB as float32)

There is deliberately no BatchNorm: its running statistics behave badly when
averaged across non-IID clients, which would blur the effect we want to measure.
"""
from __future__ import annotations

import torch
from torch import nn


class CifarCNN(nn.Module):
    def __init__(self, num_classes: int = 10) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),   # 32x32x3  -> 32x32x32
            nn.ReLU(),
            nn.MaxPool2d(2),                              #          -> 16x16x32
            nn.Conv2d(32, 64, kernel_size=3, padding=1),  #          -> 16x16x64
            nn.ReLU(),
            nn.MaxPool2d(2),                              #          -> 8x8x64
            nn.Conv2d(64, 64, kernel_size=3, padding=1),  #          -> 8x8x64
            nn.ReLU(),
            nn.MaxPool2d(2),                              #          -> 4x4x64
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),                                 # 4*4*64 = 1024 features
            nn.Linear(64 * 4 * 4, 128),
            nn.ReLU(),
            nn.Dropout(0.3),                              # reduces overfitting over 40 epochs
            nn.Linear(128, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(x))


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())
