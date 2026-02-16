#!/usr/bin/env python3
from __future__ import annotations
from models.logistic import make_model as make_logistic
from models.svm import make_model as make_svm
from models.knn import make_model as make_knn
from models.xgb import make_model as make_xgb

_MODELS = {
    "logistic": make_logistic,
    "svm": make_svm,
    "knn": make_knn,
    "xgb": make_xgb,
}

def get_model(name: str, **kwargs):
    name = name.strip().lower()
    if name not in _MODELS:
        raise ValueError(f"Unknown model: {name}. Available: {available_models()}")
    return _MODELS[name](**kwargs)

def available_models():
    return sorted(_MODELS.keys())
