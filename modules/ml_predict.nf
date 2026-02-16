#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.python    = "python3"
params.drug      = null
params.species   = null
params.model     = null // logistic, xgb, svm, knn, mlp
params.matrix    = null
params.model_dir = null
params.outdir    = null


process PREDICT {

  tag "${species}_${drug}_${model}"

  publishDir "${workflow.launchDir}/${params.outdir}/preds/${species}/${drug}/${model}", mode: "copy", overwrite: true

  input:
  val species
  val drug
  val model
  path matrix
  path model_dir

  output:
  path "${species}_${drug}_${model}_preds.csv"

  script:
  """
  set -euo pipefail
  ${params.python} "${workflow.launchDir}/read2pred/predict.py" \\
    --model-dir "${model_dir}" \\
    --matrix "${matrix}" \\
    --out "${species}_${drug}_${model}_preds.csv"
  """
}


workflow {

  if(
    !params.drug ||
    !params.species ||
    !params.model ||      // logistic, xgb, svm, knn, mlp
    !params.outdir
  ) {
    error """
Usage:
nextflow run modules/ml_predict.nf \\
  --drug INH \\
  --species H37Rv \\
  --model logistic \\
  --outdir results

Optional:
  --matrix ${workflow.launchDir}/data/ml/H37Rv_INH_presence_absence.csv
  --model_dir ${workflow.launchDir}/results/models/H37Rv/INH/logistic/logistic
"""
  }

  def matrix_path
  if( params.matrix != null ) {
    matrix_path = file(params.matrix)
  }
  else {
    matrix_path = file("${workflow.launchDir}/data/ml/${params.species}_${params.drug}_presence_absence.csv")
  }

  if( params.model_dir == null ) {
    error "You must provide --model_dir when running ml_predict.nf standalone"
  }

  def model_path = file(params.model_dir)

  PREDICT(
    params.species,
    params.drug,
    params.model,
    matrix_path,
    model_path
  )
}
