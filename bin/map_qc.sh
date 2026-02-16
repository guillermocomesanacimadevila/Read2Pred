#!/usr/bin/env bash
set -euo pipefail

# arguments
# sample ID -> unique() -> compile all sample IDs onto list ...
# ... pair with corresponding reads
# in QC script -> clumped into the same dir -> suscept and resistant
# compile two lists with asmple names for each
# var call separately -> save onto -> ${workflow.launchDir}/data/vcfs/${drug}/S or R

SPECIES=$1
REF=$2
FASTQ_BASE=$3
OUTDIR=$4
CPUS=$5

mkdir -p "$OUTDIR"
INDEX_PREFIX="$OUTDIR/${SPECIES}_index"

if [ ! -f "${INDEX_PREFIX}.1.bt2" ]; then
  bowtie2-build "$REF" "$INDEX_PREFIX"
fi

OUTFILE="$OUTDIR/${SPECIES}_mapping_qc.tsv"
echo "species	sample	phenotype	mapping_rate" > "$OUTFILE"
for PHENO in S R
do
  PHENO_DIR="$FASTQ_BASE/$PHENO"
  for SAMPLE_PATH in "$PHENO_DIR"/*
  do
    SAMPLE=$(basename "$SAMPLE_PATH")
    R1="$SAMPLE_PATH/${SAMPLE}_1.fastq.gz"
    R2="$SAMPLE_PATH/${SAMPLE}_2.fastq.gz"
    LOG="$OUTDIR/${SAMPLE}.bowtie2.log"
    bowtie2 \
      -x "$INDEX_PREFIX" \
      -1 "$R1" \
      -2 "$R2" \
      -p "$CPUS" \
      -S /dev/null \
      2> "$LOG"
    RATE=$(grep "overall alignment rate" "$LOG" | awk '{print $1}')
    echo "$SPECIES	$SAMPLE	$PHENO	$RATE" >> "$OUTFILE"
  done
done
