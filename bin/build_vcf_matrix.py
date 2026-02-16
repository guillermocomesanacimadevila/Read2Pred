#!/usr/bin/env python3
import pandas as pd
import polars as pl
import numpy as np
import pyarrow as pa
import argparse
import os
import gzip
from pathlib import Path

# Remove INDELs
def vcf_to_df(vcf_file_path):
    b = {"A", "T", "G", "C"}
    opener = gzip.open if str(vcf_file_path).endswith(".gz") else open
    rows = []
    header = None
    with opener(vcf_file_path, "rt") as vcf_file:
        for line in vcf_file:
            if line.startswith("##"):
                continue
            if line.startswith("#"):
                header = line.lstrip("#").rstrip("\n").split("\t")
            else:
                rows.append(line.rstrip("\n").split("\t"))
    df = pd.DataFrame(rows, columns=header)
    snp = df["REF"].isin(b) & df["ALT"].isin(b) & (df["REF"].str.len()==1) & (df["ALT"].str.len()==1)
    df = df[snp]
    df["rsID"] = (
        df["CHROM"].astype(str) + ":" +
        df["POS"].astype(str) + ":" +
        df["REF"].astype(str) + ":" +
        df["ALT"].astype(str)
    )
    df.drop(["ID"], axis=1, inplace=True)
    df.rename(columns={"rsID": "ID"}, inplace=True)
    df = pl.from_pandas(df)
    return df

# now we need to parse that function through all resistant and susceptible sample and compile whole .unique() SNPs
# ls = ['R', 'S']
# for files in os.listdir()
# for file in f"./{[i for i in ls]}"
def generate_snp_matrix(vcf_root: str, species: str, drug: str, out_dir: str):
    out_dir = Path(out_dir)
    typ = ["S", "R"]
    snps = []
    for t in typ:
        root_dir = Path(vcf_root) / species / drug / t
        for vcf in root_dir.glob("*/*.vcf.gz"):
            sample = vcf.parent.name
            vcf_file_path = vcf_to_df(vcf)
            snps.append(vcf_file_path["ID"].unique())
    all_snps = []
    for s in snps:
        all_snps.extend(s.to_list())
    return (pd.DataFrame({"ID": sorted(set(all_snps))})).to_csv(out_dir / f"{species}_{drug}_unique_snps.txt", sep="\t", index=False)

#a = vcf_to_df("../data/vcfs/H37Rv/INH/R/ERR2510727/ERR2510727.vcf.gz")
#print(a.columns)
# print(a["rsID"].value_counts())
# need to build: NC_000962.3:2155168:C:T
#print(generate_snp_matrix("H37Rv", "INH"))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--species", type=str, required=True)
    parser.add_argument("--drug", type=str, required=True)
    parser.add_argument("--out_dir", type=str, required=True)
    parser.add_argument("--vcf_root", type=str, required=True)
    args = parser.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    generate_snp_matrix(args.vcf_root, args.species, args.drug, args.out_dir)

if __name__ == "__main__":
    main()