#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.drug = null
params.fastq = null
params.cpus = 4
params.bash = 'bash'
params.outdir = 'qc'

if( !params.drug || !params.fastq ) {
    error "You must provide --drug and --fastq"
}

process FASTQC {

  tag "${params.drug}_fastqc"

  cpus params.cpus
  publishDir "${params.outdir}/fastqc/${params.drug}", mode: 'copy', overwrite: true

  input:
  path fastqs

  output:
  path "*_fastqc.zip"
  path "*_fastqc.html"

  script:
  """
  ${params.bash} "${workflow.launchDir}/bin/fastqc.sh" "." "${task.cpus}" ${fastqs.join(' ')}
  """
}

process MULTIQC {

  tag "${params.drug}_multiqc"

  publishDir "${params.outdir}/multiqc/${params.drug}", mode: 'copy', overwrite: true

  input:
  val drug

  output:
  path "multiqc_report.html"
  path "multiqc_data"

  script:
  """
  set -euo pipefail
  multiqc "${workflow.launchDir}/${params.outdir}/fastqc/${drug}" -o .
  """
}

workflow {

  fastqs_ch = Channel.fromPath(params.fastq, checkIfExists: true).collect()
  FASTQC(fastqs_ch)
  MULTIQC(params.drug)
}


// nextflow run modules/qc.nf --drug INH --fastq "data/fastq/INH/*/*/*.fastq.gz" --cpus 4 --outdir qc

