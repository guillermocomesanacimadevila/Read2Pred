#!/usr/bin/env nextflow
nextflow.enable.dsl=2

params.python               = "python3"
params.drug                 = null
params.species              = null
params.model                = null // logistic, xgb, svm, knn, mlp
params.matrix               = null
params.test_size            = null // default = 0.2
params.seed                 = null // does not matter
params.min_count            = null // default = 3
params.balance              = null // default = balance
params.balance_threshold    = null // default = 0.4
params.splits               = null // default = 5
params.repeats              = null // default = 3
params.outdir               = null


process TRAIN {

  tag "${species}_${drug}_${model}"

  publishDir "${workflow.launchDir}/${params.outdir}/models/${species}/${drug}/${model}", mode: "copy", overwrite: true

  input:
  val species
  val drug
  val model
  path matrix

  output:
  path "${model}", emit: model_dir
  path "${model}/model.pkl"
  path "${model}/features.json"
  path "${model}/config.json"
  path "${model}/meta.json"
  path "${model}/gridsearch.json"
  path "${model}/test_metrics.json"
  path "${model}/test_preds.csv"

  script:
  def do_balance = params.balance != null && params.balance.toString().toLowerCase() in ["true","1","yes"]
  def bal_flag = do_balance ? "--balance" : ""
  """
  set -euo pipefail
  ${params.python} "${workflow.launchDir}/read2pred/train.py" \\
    --matrix "${matrix}" \\
    --model "${model}" \\
    --test-size ${params.test_size} \\
    --seed ${params.seed} \\
    --min-count ${params.min_count} \\
    ${bal_flag} \\
    --balance-threshold ${params.balance_threshold} \\
    --splits ${params.splits} \\
    --repeats ${params.repeats} \\
    --outdir .
  """
}

workflow {

  if(
    !params.drug ||
    !params.species ||
    !params.model ||                        // logistic, xgb, svm, knn, mlp
    params.test_size == null ||             // default = 0.2
    params.seed == null ||                  // does not matter
    params.min_count == null ||             // default = 3
    params.balance_threshold == null ||     // default = 0.4
    params.splits == null ||                // default = 5
    params.repeats == null ||               // default = 3
    !params.outdir
  ) {
    error """
Usage:
nextflow run modules/ml_train.nf \\
  --drug INH \\
  --species H37Rv \\
  --model logistic \\
  --test_size 0.2 \\
  --seed 42 \\
  --min_count 3 \\
  --balance true \\
  --balance_threshold 0.4 \\
  --splits 5 \\
  --repeats 3 \\
  --outdir results

Optional:
  --matrix data/ml/H37Rv_INH_presence_absence.csv
"""
  }

  def matrix_path
  if( params.matrix != null ) {
    matrix_path = file(params.matrix)
  }
  else {
    matrix_path = file("${workflow.launchDir}/data/ml/${params.species}_${params.drug}_presence_absence.csv")
  }

  TRAIN(
    params.species,
    params.drug,
    params.model,
    matrix_path
  )
}
