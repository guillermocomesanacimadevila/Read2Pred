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

include { ML_TRAIN_PRED } from "./ml_train_pred"


workflow {

  if(
    !params.drug ||
    !params.species ||
    !params.model ||                    // logistic, xgb, svm, knn, mlp
    params.test_size == null ||         // default = 0.2
    params.seed == null ||              // does not matter
    params.min_count == null ||         // default = 3
    params.balance_threshold == null || // default = 0.4
    params.splits == null ||            // default = 5
    params.repeats == null ||           // default = 3
    !params.outdir
  ) {
    error """
Usage:
nextflow run subworkflows/run_ml_train_pred.nf \\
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
"""
  }

  def matrix_path
  if( params.matrix != null ) {
    matrix_path = file(params.matrix)
  }
  else {
    matrix_path = file("${workflow.launchDir}/data/ml/${params.species}_${params.drug}_presence_absence.csv")
  }

  ML_TRAIN_PRED(params.species, params.drug, matrix_path)
}
