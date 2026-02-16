#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.python = "python3"
params.species = null
params.drug = null
params.vcf_root = "${workflow.launchDir}/data/vcfs"

process GET_SNPS {

  tag "${species}_${drug}_snps"

  publishDir "${workflow.launchDir}/data/snps", mode: "copy", overwrite: true

  input:
  val species
  val drug

  output:
  path "${species}_${drug}_unique_snps.txt"

  script:
  """
  set -euo pipefail

  ${params.python} "${workflow.launchDir}/bin/build_vcf_matrix.py" \
    --vcf_root "${params.vcf_root}" \
    --species "${species}" \
    --drug "${drug}" \
    --out_dir "."
  """
}

workflow {

  if( !params.drug || !params.species ) {
    error "Usage: nextflow run modules/get_snps.nf --drug INH --species H37Rv"
  }

  GET_SNPS(params.species, params.drug)
}

// nextflow run modules/get_snps.nf \
//   --species H37Rv \
//   --drug INH




