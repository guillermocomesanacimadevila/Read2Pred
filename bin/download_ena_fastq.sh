#!/usr/bin/env bash
set -euo pipefail

runs_file="$1"
out_dir="$2"

mkdir -p "$out_dir"
while read -r acc; do
  [ -z "$acc" ] && continue
  echo "==> $acc"
  fastq_ftp="$(
    curl -fsSL "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=${acc}&result=read_run&fields=fastq_ftp&format=tsv" \
    | awk 'NR==2{print $2}'
  )"
  [ -z "$fastq_ftp" ] && continue
  [ "$fastq_ftp" = "fastq_ftp" ] && continue
  mkdir -p "${out_dir}/${acc}"
  IFS=';' read -r -a files <<< "$fastq_ftp"
  for f in "${files[@]}"; do
    url="https://${f}"
    out="${out_dir}/${acc}/$(basename "$f")"
    echo "   -> $(basename "$f")"
    curl -fL --retry 5 --retry-delay 3 -o "$out" "$url"
  done
done < "$runs_file"


# ./bin/download_ena_fastq.sh data/tabs/S/inh10_INH_runs.txt data/fastq/INH/S
# ./bin/download_ena_fastq.sh data/tabs/R/inh10_INH_runs.txt data/fastq/INH/R