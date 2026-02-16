#!/usr/bin/env python3
import argparse
import gzip
import os
from pathlib import Path
import numpy as np
import pandas as pd

#build_feature_matrix.py
#print(df.head())
# make another col with the sample IDs - transverse col
# fill Nas with 0 for now
# add suseptible and resistant labels
# bring all other features from raw VCFs onto feature matrix
# df.dropna()
# more exploratory stuff
# Split
# ML

def build_presence_absence_matrix(snp_file: Path, sus_dir: Path, res_dir: Path, out_path: Path) -> pd.DataFrame:
    b = {"A", "T", "G", "C"}
    snp_df = pd.read_csv(snp_file)
    snps = snp_df["ID"].astype(str).tolist()
    sus_vcfs = sorted([p for p in sus_dir.rglob("*") if p.is_file() and (p.name.endswith(".vcf.gz") or p.name.endswith(".vcf"))])
    res_vcfs = sorted([p for p in res_dir.rglob("*") if p.is_file() and (p.name.endswith(".vcf.gz") or p.name.endswith(".vcf"))])
    all_vcfs = res_vcfs + sus_vcfs
    samples = [p.name for p in all_vcfs]
    X = pd.DataFrame(0, index=samples, columns=snps, dtype=np.int8)
    sus_names = {p.name for p in sus_vcfs}
    X["Label"] = [1 if s in sus_names else 0 for s in X.index]
    snp_cols = set(X.columns)
    snp_cols.remove("Label")
    for vcf_path in all_vcfs:
        opener = gzip.open if str(vcf_path).endswith(".gz") else open
        rows = []
        header = None
        with opener(vcf_path, "rt") as vcf_file:
            for line in vcf_file:
                if line.startswith("##"):
                    continue
                if line.startswith("#"):
                    header = line.lstrip("#").rstrip("\n").split("\t")
                else:
                    rows.append(line.rstrip("\n").split("\t"))
        if not header or not rows:
            continue
        df = pd.DataFrame(rows, columns=header)
        snp_mask = (
            df["REF"].isin(b) &
            df["ALT"].isin(b) &
            (df["REF"].str.len() == 1) &
            (df["ALT"].str.len() == 1)
        )
        df = df.loc[snp_mask, ["CHROM", "POS", "REF", "ALT"]]
        df["ID"] = (
            df["CHROM"].astype(str) + ":" +
            df["POS"].astype(str) + ":" +
            df["REF"].astype(str) + ":" +
            df["ALT"].astype(str)
        )
        present = set(df["ID"].astype(str).tolist())
        sample = vcf_path.name
        for snp in present:
            if snp in snp_cols:
                X.loc[sample, snp] = 1
    out_path.parent.mkdir(parents=True, exist_ok=True)
    X.to_csv(out_path, index=True)
    return X

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snp_file", type=Path, required=True)
    parser.add_argument("--sus_dir", type=Path, required=True)
    parser.add_argument("--res_dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    X = build_presence_absence_matrix(args.snp_file, args.sus_dir, args.res_dir, args.out)
    print("Saved:", args.out)
    print("Shape:", X.shape)
    print(X["Label"].value_counts())

if __name__ == "__main__":
    main()
