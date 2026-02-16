#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.bash = "bash"
params.drug = null
params.species = null
params.ref = null
params.cpus = 4

process VARIANT_CALLING {

  tag "${label}:${sample}"

  publishDir "${workflow.launchDir}/data/vcfs/${species}/${drug}/${label}/${sample}", mode: "copy", overwrite: true

  input:
  tuple val(drug), val(species), val(label), val(sample), path(ref), path(bam), val(cpus)

  output:
  path "${sample}.vcf.gz"
  path "${sample}.vcf.gz.tbi"

  script:
  """
  set -euo pipefail
  ${params.bash} "${workflow.launchDir}/bin/varcall.sh" \
    "${sample}" \
    "${drug}" \
    "${species}" \
    "${ref}" \
    "${bam}" \
    "${sample}" \
    "${cpus}"
  """
}

workflow {

  if( !params.drug || !params.species || !params.ref ) {
    error "Usage: nextflow run modules/varcall.nf --drug INH --species H37Rv --ref data/ref/...fna --cpus 4"
  }

  Channel
    .fromPath("${workflow.launchDir}/aln/${params.species}/${params.drug}/{S,R}/*/*.bam", checkIfExists: true)
    .map { bam ->
      def p = bam.toString()
      def label = p.contains("/S/") ? "S" : "R"
      def sample = bam.baseName
      tuple(params.drug, params.species, label, sample, file(params.ref), bam, params.cpus)
    }
    | VARIANT_CALLING
}
