#!/usr/bin/env python3
from __future__ import annotations
import argparse
import json
import pickle
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--matrix", type=Path, required=True)
    ap.add_argument("--label-col", type=str, default="Label")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    model = pickle.load(open(args.model_dir / "model.pkl", "rb"))
    features = json.loads((args.model_dir / "features.json").read_text())["features"]
    df = pd.read_csv(args.matrix, index_col=0)
    y = df[args.label_col].astype(int).values if args.label_col in df.columns else None
    X_df = df.drop(columns=[args.label_col]) if args.label_col in df.columns else df
    for f in features:
        if f not in X_df.columns:
            X_df[f] = 0
    X = X_df[features].to_numpy(dtype=np.float32)
    prob1 = model.predict_proba(X)[:, 1] if hasattr(model, "predict_proba") else model.predict(X).astype(float)
    pred = (prob1 >= 0.5).astype(int)
    out = pd.DataFrame({"sample": X_df.index.astype(str), "prob_label1": prob1, "pred_label": pred})
    if y is not None:
        out["true_label"] = y
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False)
    print("Saved:", args.out)
    print(out.head(10).to_string(index=False))

if __name__ == "__main__":
    main()
