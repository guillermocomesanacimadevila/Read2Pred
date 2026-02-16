#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="$1"
CPUS="$2"
INPUT="$3"
# -t how many CPUS
# -o out dir

mkdir -p "$OUT_DIR"
fastqc -t "$CPUS" -o "$OUT_DIR" $INPUT

#  bash bin/fastqc.sh qc/fastqc/INH 4 "data/fastq/INH/*/*/*.fastq.gz"
# multiqc qc