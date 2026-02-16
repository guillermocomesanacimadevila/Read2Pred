#!/usr/bin/env nextflow
nextflow.enable.dsl=2

include { TRAIN }   from "../modules/ml_train"
include { PREDICT } from "../modules/ml_predict"

workflow ML_TRAIN_PRED {

  take:
    species
    drug
    matrix

  main:

    if(
      !params.model ||                       // logistic, xgb, svm, knn, mlp
      params.test_size == null ||            // default = 0.2
      params.seed == null ||                 // does not matter
      params.min_count == null ||            // default = 3
      params.balance_threshold == null ||    // default = 0.4
      params.splits == null ||               // default = 5
      params.repeats == null ||              // default = 3
      !params.outdir
    ) {
      error """
Missing params for ML subworkflow.
Expected:
  --model
  --test_size
  --seed
  --min_count
  --balance
  --balance_threshold
  --splits
  --repeats
  --outdir
"""
    }

    train_out = TRAIN(species, drug, params.model, matrix)
    PREDICT(species, drug, params.model, matrix, train_out.model_dir)

  emit:
    matrix
}
