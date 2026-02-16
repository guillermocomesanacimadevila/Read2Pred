#!/usr/bin/env bash
set -euo pipefail

# varcall them onto data/drug/vcfs
# -> create a list in .py later with S and R samples

SAMPLE_ID=$1
DRUG=$2
SPECIES=$3
REF=$4
BAM=$5
OUT_PREFIX=$6
CPUS=${7:-4}

mkdir -p "$(dirname "$OUT_PREFIX")"
bcftools mpileup \
  --threads "$CPUS" \
  -f "$REF" \
  -a DP,AD \
  -Ou \
  "$BAM" \
| bcftools call \
  --threads "$CPUS" \
  -mv \
  -Oz \
  -o "${OUT_PREFIX}.vcf.gz"

bcftools index -t "${OUT_PREFIX}.vcf.gz"