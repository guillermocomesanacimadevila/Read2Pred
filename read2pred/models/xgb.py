#!/usr/bin/env python3
from __future__ import annotations
try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except:
    HAS_XGB = False

def make_model(
    seed: int = 0,
    n_estimators: int = 500,
    max_depth: int = 6,
    learning_rate: float = 0.01,
    subsample: float = 0.8,
    colsample_bytree: float = 0.8,
    reg_lambda: float = 1.0,
    reg_alpha: float = 0.0,
    min_child_weight: float = 1.0,
    scale_pos_weight: float = 1.0):
    if not(HAS_XGB):
        raise RuntimeError('XGBoost not installed')
    return XGBClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        subsample=subsample,
        colsample_bytree=colsample_bytree,
        reg_lambda=reg_lambda,
        reg_alpha=reg_alpha,
        min_child_weight=min_child_weight,
        scale_pos_weight=scale_pos_weight,
        seed=seed,
        n_jobs=-1,
        tree_method='hist',
        eval_metric='mlogloss',
        objective="binary:logistic"
    )