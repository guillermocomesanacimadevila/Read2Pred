#!/usr/bin/env python3
from __future__ import annotations
from sklearn.svm import SVC

def make_model(
    C: float = 1.0,
    gamma="scale", # "scale" | "auto" | float
    seed: int = 0,
    class_weight="balanced", # None | "balanced"
    probability: bool = True):
    return SVC(
        C=C,
        gamma=gamma,
        kernel="rbf", # can be linear
        probability=probability,
        random_state=seed,
        class_weight=class_weight,
    )