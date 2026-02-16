#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.bash = "bash"
params.drug = null
params.species = null
params.ref = null
params.cpus = 4

process ALIGNMENT {

    tag "${sample}"

    publishDir "${workflow.launchDir}/aln/${species}/${drug}/${label}/${sample}", mode: "copy", overwrite: true

    input:
    tuple val(drug),
          val(species),
          val(label),
          val(sample),
          path(ref),
          path(r1),
          path(r2),
          val(cpus)

    output:
    path "${sample}.bam"
    path "${sample}.bam.bai"
    path "${sample}.flagstat.txt"
    path "${sample}.idxstats.txt"

    script:
    """
    ${params.bash} "${workflow.launchDir}/bin/align_bwa.sh" \
      "${drug}" \
      "${ref}" \
      "${r1}" \
      "${r2}" \
      "${sample}" \
      "${cpus}"
    """
}

workflow {

    if( !params.drug || !params.species || !params.ref ) {
        error "Usage: nextflow run modules/alignment.nf --drug INH --species H37Rv --ref data/ref/...fna --cpus 4"
    }

    reads_ch = Channel.fromFilePairs(
        "${workflow.launchDir}/data/fastq/${params.drug}/{S,R}/*/*_{1,2}.fastq.gz",
        flat: true
    )
    jobs_ch = reads_ch.map { sample, r1, r2 ->
        def label = r1.toString().contains("/S/") ? "S" : "R"
        tuple(params.drug, params.species, label, sample, file(params.ref), r1, r2, params.cpus)
    }
    ALIGNMENT(jobs_ch)
}
