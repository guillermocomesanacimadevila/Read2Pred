#!/usr/bin/env python3
import pandas as pd
import argparse
from pathlib import Path
import os

# python explore.py --drug INH --n_per_class 10 --out_prefix inh
# DRUGS = [
#     "INH",  # isoniazid
#     "RIF",  # rifampicin
#     "RFB",  # rifabutin
#     "EMB",  # ethambutol
#     "ETH",  # ethionamide
#     "AMI",  # amikacin
#     "KAN",  # kanamycin
#     "LEV",  # levofloxacin
#     "MXF",  # moxifloxacin
#     "CFZ",  # clofazimine
#     "LZD",  # linezolid
#     "DLM",  # delamanid
#     "BDQ",  # bedaquiline
# ]

# df = pd.read_csv("../data/tabs/CRyPTIC_reuse_table_20240917.csv")
# print(df.columns)
# print(df["ENA_RUN"].unique())
# df_S = df[(df["INH_BINARY_PHENOTYPE"] == "S") & (df["INH_PHENOTYPE_QUALITY"] == "HIGH")][["ENA_RUN"]]
# print(len(df_S))
# df_R = df[(df["INH_BINARY_PHENOTYPE"] == "R") & (df["INH_PHENOTYPE_QUALITY"] == "HIGH")][["ENA_RUN"]]
# print(len(df_R))

def parse_reads(df: pd.DataFrame, drug: str, n_per_class: int, seed: int = 1):
    pheno = df[
        (df[f"{drug}_BINARY_PHENOTYPE"].notna()) &
        (df[f"{drug}_PHENOTYPE_QUALITY"] == "HIGH") &
        (df["ENA_RUN"].notna())
    ].copy()
    y = pheno[f"{drug}_BINARY_PHENOTYPE"].astype(str).str.upper().str.strip()
    y = y.replace({"0": "S", "1": "R", "SUSCEPTIBLE": "S", "RESISTANT": "R"})
    pheno["_y"] = y
    resistant = pheno[pheno["_y"] == "R"]
    susceptible = pheno[pheno["_y"] == "S"]
    resistant = resistant.sample(n=min(n_per_class, len(resistant)), random_state=seed)
    susceptible = susceptible.sample(n=min(n_per_class, len(susceptible)), random_state=seed)
    sub = pd.concat([resistant, susceptible], axis=0).drop(columns=["_y"])
    return sub

def main():
    suscep_dir = Path("../data/tabs/S")
    resistant_dir = Path("../data/tabs/R")
    os.makedirs(suscep_dir, exist_ok=True)
    os.makedirs(resistant_dir, exist_ok=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("--drug", required=True)
    parser.add_argument("--n_per_class", type=int, required=True)
    parser.add_argument("--out_prefix", default="subset")
    args = parser.parse_args()
    df = pd.read_csv("../data/tabs/CRyPTIC_reuse_table_20240917.csv")
    sub = parse_reads(df, args.drug, args.n_per_class)
    col = f"{args.drug}_BINARY_PHENOTYPE"
    sub_S = sub[sub[col] == "S"]
    sub_R = sub[sub[col] == "R"]
    sub_S["ENA_RUN"].to_csv(
        suscep_dir / f"{args.out_prefix}_{args.drug}_runs.txt",
        index=False,
        header=False
    )
    sub_R["ENA_RUN"].to_csv(
        resistant_dir / f"{args.out_prefix}_{args.drug}_runs.txt",
        index=False,
        header=False
    )
    keep = ["ENA_RUN", "UNIQUEID", col, f"{args.drug}_MIC"]
    sub_S[keep].to_csv(
        suscep_dir / f"{args.out_prefix}_{args.drug}_labels.csv",
        index=False
    )
    sub_R[keep].to_csv(
        resistant_dir / f"{args.out_prefix}_{args.drug}_labels.csv",
        index=False
    )
    print("Wrote", len(sub), "isolates")
    print("S:", len(sub_S))
    print("R:", len(sub_R))


if __name__ == "__main__":
    main()

