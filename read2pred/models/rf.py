#!/usr/bin/env python3
from __future__ import annotations
from sklearn.esemble import RandomForestClassifier

def make_model(
        n_estimators=100,
        gamma="auto",
        class_weight="balanced",
        max_depth=10,
        min_samples_split=2,
        min_samples_leaf=1,
        seed: int=0):
    return RandomForestClassifier(
        n_estimators=n_estimators,
        gamma=gamma,
        class_weight=class_weight,
        max_depth=max_depth,
        min_samples_split=min_samples_split,
        min_samples_leaf=min_samples_leaf,
        random_state=seed,
        n_jobs=-1
    )