#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from shap.benchmark.plots import make_grid
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, average_precision_score, log_loss, accuracy_score, confusion_matrix
from models import get_model, available_models
from utils import *

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", type=Path, required=True)
    ap.add_argument("--model", type=str, default="logistic", choices=available_models())
    ap.add_argument("--label-col", type=str, default="Label")
    ap.add_argument("--test-size", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-count", type=int, default=2)
    ap.add_argument("--balance", action="store_true")
    ap.add_argument("--balance-threshold", type=float, default=0.4)
    ap.add_argument("--splits", type=int, default=5)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--outdir", type=Path, default=Path("../outputs/models"))
    args = ap.parse_args()
    X_df, y = load_matrix(args.matrix, label_col=args.label_col)
    X_df = filter_features(X_df, min_count=args.min_count)
    counts_before = pd.Series(y).value_counts().to_dict()
    if args.balance:
        X_df, y = class_balancing(args.matrix, threshold=args.balance_threshold, seed=args.seed)
        if not isinstance(X_df, pd.DataFrame):
            X_df = pd.DataFrame(X_df)
        X_df = filter_features(X_df, min_count=args.min_count)
        y = np.asarray(y).astype(int)
    counts_used = pd.Series(y).value_counts().to_dict()
    features = X_df.columns.tolist()
    X = X_df.to_numpy(dtype=np.float32)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=args.test_size,
        random_state=args.seed,
        stratify=y
    )
    model = get_model(args.model, seed=args.seed)
    gs = make_grid(model, args.model, args.seed, args.splits, args.repeats)
    gs.fit(X_train, y_train)
    best = gs.best_estimator_
    proba_test = best.predict_proba(X_test)[:, 1] if hasattr(best, "predict_proba") else None
    pred_test = best.predict(X_test)
    test_metrics = {"accuracy": float(accuracy_score(y_test, pred_test))}
    if proba_test is not None:
        test_metrics.update({
            "roc_auc": float(roc_auc_score(y_test, proba_test)),
            "avg_precision": float(average_precision_score(y_test, proba_test)),
            "log_loss": float(log_loss(y_test, proba_test, labels=[0, 1])),
        })
    cm_test = confusion_matrix(y_test, pred_test)
    best.fit(X, y)
    model_path = save_pkl(best, args.model, out_dir=args.outdir)
    out_dir = model_path.parent
    save_json(out_dir / "features.json", {"features": features})
    save_json(out_dir / "config.json", {
        "matrix": str(args.matrix),
        "label_col": args.label_col,
        "model": args.model,
        "seed": args.seed,
        "min_count": args.min_count,
        "balance": bool(args.balance),
        "balance_threshold": args.balance_threshold,
        "test_size": args.test_size,
        "splits": args.splits,
        "repeats": args.repeats,
        "scoring": "neg_log_loss",
    })
    save_json(out_dir / "meta.json", {
        "n_samples": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "class_counts_before": counts_before,
        "class_counts_used": counts_used,
        "confusion_matrix_test": cm_test.tolist(),
    })
    save_json(out_dir / "gridsearch.json", {
        "best_params": gs.best_params_,
        "best_score_neg_log_loss": float(gs.best_score_),
        "refit": True,
    })
    save_json(out_dir / "test_metrics.json", test_metrics)

    test_preds = pd.DataFrame({
        "y_true": y_test.astype(int),
        "y_pred": pred_test.astype(int),
    })
    if proba_test is not None:
        test_preds["prob_label1"] = proba_test
    test_preds.to_csv(out_dir / "test_preds.csv", index=False)

    print("Saved model:", model_path)
    print("Best params:", gs.best_params_)
    print("Test metrics:", test_metrics)

if __name__ == "__main__":
    main()