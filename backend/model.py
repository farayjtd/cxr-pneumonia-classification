"""Arsitektur asli 06_Comparison.ipynb, Cell 10.

Perbedaan yang disengaja: weights=None. Bobot ImageNet tidak perlu diunduh
karena seluruh parameter harus dimuat dari checkpoint penelitian (.pth).
"""

import torch.nn as nn
from torchvision import models

EXPECTED_PARAMETERS = 3_011_329
IMAGE_SIZE = 224


def build_model():
    model = models.mobilenet_v2(weights=None)
    in_features = model.last_channel
    model.classifier = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(in_features, 512),
        nn.ReLU(),
        nn.Dropout(0.4),
        nn.Linear(512, 256),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(256, 1),
    )
    return model


def count_parameters(model):
    return sum(p.numel() for p in model.parameters())
