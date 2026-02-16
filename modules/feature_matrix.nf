#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.python = "python3"
params.species = null
params.drug = null
params.snp_file = null

process FEATURE_MATRIX {

  tag "${species}_${drug}_feature_matrix"

  publishDir "${workflow.launchDir}/data/ml", mode: "copy", overwrite: true

  input:
    val species
    val drug
    path snp_file

  output:
    path "${species}_${drug}_presence_absence.csv"

  script:
  """
  set -euo pipefail
  ${params.python} "${workflow.launchDir}/ml/read2pred/build_feature_matrix.py" \\
    --snp_file "${snp_file}" \\
    --sus_dir "${workflow.launchDir}/data/vcfs/${species}/${drug}/S" \\
    --res_dir "${workflow.launchDir}/data/vcfs/${species}/${drug}/R" \\
    --out "${species}_${drug}_presence_absence.csv"
  """
}

workflow {

  if( !params.drug || !params.species || !params.snp_file ) {
    error "Usage: nextflow run modules/feature_matrix.nf --drug INH --species H37Rv --snp_file data/snps/H37Rv_INH_unique_snps.txt"
  }

  FEATURE_MATRIX(params.species, params.drug, file(params.snp_file))
}

// nextflow run modules/feature_matrix.nf \
//   --species H37Rv \
//   --drug INH \
//   --snp_file data/snps/H37Rv_INH_unique_snps.txt
