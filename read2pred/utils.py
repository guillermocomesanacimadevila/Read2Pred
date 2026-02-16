#!/usr/bin/env python3
import os
import numpy as np
import pandas as pd
from pathlib import Path
import json
import pickle
from sklearn.model_selection import RepeatedStratifiedKFold, GridSearchCV
from imblearn.over_sampling import RandomOverSampler

#from sklearn.neighbors import KNeighborsClassifier
#knn = KNeighborsClassifier()
#from xgboost import XGBClassifier
#xgb = XGBClassifier()
# save as pickle file
# grids
# cross val
# include cv 95% CIs
# save as .pkl files
#dat = "../data/ml/H37Rv_INH_presence_absence.csv"

def save_json(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2))

def load_matrix(matrix_csv: Path, label_col: str = "Label"):
    df = pd.read_csv(matrix_csv, index_col=0)
    if label_col not in df.columns:
        raise ValueError(f"Column {label_col} not found in {matrix_csv}")
    y = df[label_col].astype(int).values
    X = df.drop(columns=[label_col])
    return X, y

def save_pkl(model, model_name: str, out_dir: Path = Path("../outputs/models")):
    model_dir = out_dir / model_name
    model_dir.mkdir(parents=True, exist_ok=True)
    path = model_dir / "model.pkl"
    with open(path, "wb") as f:
        pickle.dump(model, f)
    return path

def filter_features(X: pd.DataFrame, min_count = 2):
    col_sum = X.sum(axis=0)
    keep = (col_sum > 0) & (col_sum < X.shape[0])
    X = X.loc[:, keep]
    if min_count is not None and min_count > 1:
        col_sum = X.sum(axis=0)
        X = X.loc[:, col_sum >= min_count]
    return X

# decide whether os or not?
def class_balancing(matrix_csv: Path, threshold: float = 0.4, seed: int = 42):
    df = pd.read_csv(matrix_csv, index_col=0)
    y = df["Label"].astype(int)
    X = df.drop(columns=["Label"])
    counts = y.value_counts()
    if len(counts) < 2:
        return X, y
    minority = counts.min()
    majority = counts.max()
    ir = minority / majority
    if ir <= threshold:
        ros = RandomOverSampler(random_state=seed)
        X_res, y_res = ros.fit_resample(X, y)
        return X_res, y_res
    return X, y

def get_cv(seed: int, n_splits: int, n_repeats: int):
    return RepeatedStratifiedKFold(
        n_splits=n_splits,
        random_state=seed,
        n_repeats=n_repeats,
    )

def get_param_grid(model_name: str):
    # mlp, lr, xgb, svm, -- transformer --
    model_name = model_name.lower()
    if model_name == "logistic":
        return [
            {
                "penalty": ["l1"],
                "solver": ["liblinear", "saga"],
                "C": [0.01, 0.1, 1.0, 10.0],
                "class_weight": [None, "balanced"],
                "max_iter": [1000, 5000],
            },
            {
                "penalty": ["l2"],
                "solver": ["lbfgs", "newton-cg", "liblinear", "saga"],
                "C": [0.01, 0.1, 1.0, 10.0],
                "class_weight": [None, "balanced"],
                "max_iter": [1000, 5000],
            },
            {
                "penalty": [None],
                "solver": ["lbfgs", "newton-cg", "saga"],
                "class_weight": [None, "balanced"],
                "max_iter": [1000, 5000],
            },
        ]
    if model_name == "svm":
        return {
            "kernel": ["linear", "rbf", "poly"],
            "C": [0.01, 0.1, 1.0, 10.0],
            "gamma": [0.1, 1, 10, 100],
            "class_weight": [None, "balanced"],
            "max_iter": [500, 700],
            "decision_function_shape": ["ovr"],
        }
    if model_name == "xgb":
        return {
            "n_estimators": [100, 200, 300],
            "max_depth": [4, 6, 10],
            "learning_rate": [0.01, 0.1, 1.0],
        }
    if model_name == "knn":
        return {
            "n_neighbors": [3, 5, 10],
            "leaf_size": [5, 10, 20],
            "weights": ["uniform", "distance"],
            "metric": ["minkowski", "euclidean", "chebyshev"],
        }
    raise ValueError(f"Model {model_name} not supported in Read2Pred")

def make_grid(estimator, model_name: str, seed: int, n_splits: int, n_repeats: int):
    cv = get_cv(seed=seed, n_splits=n_splits, n_repeats=n_repeats)
    grid = get_param_grid(model_name)
    gs = GridSearchCV(
        estimator=estimator,
        param_grid=grid,
        cv=cv,
        scoring="neg_log_loss",
        n_jobs=-1,
        refit=True,
    )
    return gs

#print(class_balancing(dat))