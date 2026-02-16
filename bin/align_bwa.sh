#!/usr/bin/env bash
set -euo pipefail

DRUG="$1"
REF="$2"
READ1="$3"
READ2="$4"
OUT_PREFIX="$5"
CPUS="${6:-8}"

mkdir -p "$(dirname "$OUT_PREFIX")"

if [ ! -f "${REF}.bwt" ] && [ ! -f "${REF}.0123.bwt" ]; then
  bwa index "$REF"
fi

bwa mem -t "$CPUS" "$REF" "$READ1" "$READ2" \
  | samtools view -@ "$CPUS" -b \
  | samtools sort -@ "$CPUS" -o "${OUT_PREFIX}.bam"

samtools index -@ "$CPUS" "${OUT_PREFIX}.bam"
samtools flagstat -@ "$CPUS" "${OUT_PREFIX}.bam" > "${OUT_PREFIX}.flagstat.txt"
samtools idxstats "${OUT_PREFIX}.bam" > "${OUT_PREFIX}.idxstats.txt"
