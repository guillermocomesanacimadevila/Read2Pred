#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.bash = "bash"
params.drug = null
// e.g. H37Rv
params.species = null
params.ref = null
params.cpus = 4

process MAP_READS {

    tag "${drug}_${species}_mapping"

    publishDir "${workflow.launchDir}/qc/mapping/${drug}", mode: "copy", overwrite: true

    input:
    val drug
    val species
    path ref

    output:
    path "${species}_mapping_qc.tsv"
    path "*.bowtie2.log"

    script:
    """
    ${params.bash} "${workflow.launchDir}/bin/map_qc.sh" \
      "${species}" \
      "${ref}" \
      "${workflow.launchDir}/data/fastq/${drug}" \
      "." \
      "${params.cpus}"
    """
}

workflow {

    if( !params.drug || !params.species || !params.ref ) {
        error "Usage: nextflow run modules/map.nf --drug INH --species H37Rv --ref <path> --cpus 4"
    }

    MAP_READS(params.drug, params.species, file(params.ref))
}

// nextflow run modules/map.nf \
//   --drug INH \
//   --species H37Rv \
//   --ref data/ref/H37Rv/GCF_000195955.2/GCF_000195955.2_ASM19595v2_genomic.fna \
//   --cpus 4
