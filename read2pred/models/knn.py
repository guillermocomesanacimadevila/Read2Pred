#!/usr/bin/env python3
from __future__ import annotations
from sklearn.neighbors import KNeighborsClassifier

def make_model(
        n_neighbors: int = 5,
        weights: str = 'distance', # uniform
        metric: str = "minkowski"):
    return KNeighborsClassifier(
        n_neighbors=n_neighbors,
        weights=weights,
        metric=metric,
        n_jobs=-1
    )