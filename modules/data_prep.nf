#!/usr/bin/env nextflow
nextflow.enable.dsl=2

// DRUGS = [
//      "INH",  # isoniazid
//      "RIF",  # rifampicin
//      "RFB",  # rifabutin
//      "EMB",  # ethambutol
//      "ETH",  # ethionamide
//      "AMI",  # amikacin
//      "KAN",  # kanamycin
//      "LEV",  # levofloxacin
//      "MXF",  # moxifloxacin
//      "CFZ",  # clofazimine
//      "LZD",  # linezolid
//      "DLM",  # delamanid
//      "BDQ",  # bedaquiline
//  ]

params.pybin = "python3"
params.drug = null
params.out_prefix = "subset"
params.n = null

process MAKE_SPLIT {

    tag "${drug}:${n_per_class}:${out_prefix}"

    input:
    val drug
    val n_per_class
    val out_prefix

    output:
    tuple val(drug), val(out_prefix),
          path("S/S_${out_prefix}_${drug}_runs.txt"),
          path("R/R_${out_prefix}_${drug}_runs.txt")

    script:
    """
    set -euo pipefail
    mkdir -p S R
    ( cd "${workflow.launchDir}/bin" && ${params.pybin} explore.py --drug "${drug}" --n_per_class ${n_per_class} --out_prefix "${out_prefix}" )
    cp -f "${workflow.launchDir}/data/tabs/S/${out_prefix}_${drug}_runs.txt" "S/S_${out_prefix}_${drug}_runs.txt"
    cp -f "${workflow.launchDir}/data/tabs/R/${out_prefix}_${drug}_runs.txt" "R/R_${out_prefix}_${drug}_runs.txt"
    """
}

process GET_FASTQ {

    tag "${drug}_tb_fastqs"

    input:
    tuple val(drug), val(out_prefix), path(s_runs), path(r_runs)

    script:
    """
    set -euo pipefail
    mkdir -p "${workflow.launchDir}/data/fastq/${drug}/S"
    mkdir -p "${workflow.launchDir}/data/fastq/${drug}/R"
    bash "${workflow.launchDir}/bin/download_ena_fastq.sh" "${s_runs}" "${workflow.launchDir}/data/fastq/${drug}/S"
    bash "${workflow.launchDir}/bin/download_ena_fastq.sh" "${r_runs}" "${workflow.launchDir}/data/fastq/${drug}/R"
    """
}

workflow {

    if( !params.drug || !params.n ) {
        error 'Usage: nextflow run modules/data_prep.nf --drug INH --n 10 --out_prefix inh10'
    }

    ch = MAKE_SPLIT(params.drug, params.n, params.out_prefix)
    GET_FASTQ(ch)
}
