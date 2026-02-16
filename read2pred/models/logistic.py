#!/usr/bin/env python3
from __future__ import annotations
from sklearn.linear_model import LogisticRegression

def make_model(
        penalty: str = "l1", # set default to l1 -> best performing in testing
        C: float = 1.0,
        seed: int = 0,
        max_iter: int = 2000,
        class_weight="balanced"): # can be none
    p = penalty.lower().strip()
    if p in {"none", "no", "unpenalized", "unpenalised"}:
        return LogisticRegression(
            penalty=None,
            solver="lbfgs",
            class_weight=class_weight,
            random_state=seed,
            max_iter=max_iter,
        )
    if p not in {"l1", "l2"}:
        raise ValueError(f"Invalid penalty: {p}, it must be either 'l1' or 'l2' (or 'none')")
    solver = "liblinear" if p in {"l1", "l2"} else "lbfgs"
    return LogisticRegression(
        penalty=p,
        C=C,
        solver=solver,
        class_weight=class_weight,
        random_state=seed,
        max_iter=max_iter,
    )
