import os
import sys
import numpy as np
import pandas as pd
import pickle
from params import *
from google.cloud import bigquery
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import *
from sklearn.metrics import *

os.environ["GCLOUD_PROJECT"] = synth_project
client = bigquery.Client()

# Load synthetic data
all_vars = covariates + [target_variable]
table_path = f"{synth_project}.{synth_cohort_dataset}.{synth_table}"
query = f"SELECT {', '.join(all_vars)} FROM {table_path}"
query_job = client.query(query)
synth_df = query_job.to_dataframe()
covars = synth_df[covariates]
ys = synth_df[target_variable]


# Define specificity cross validation scorer
def specificity(y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return tn / (fp + tn)


spec_scorer = make_scorer(specificity)


# Define function for fitting classifier and saving results to files
def kfold_logreg(
    covars,
    ys,
    num_folds=10,
    pickle_file="fit_classifier.pkl",
    cv_results_file="cv_results.csv",
):
    """
    Function which fits a logistic regression to predict ys from covariates,
    saves the fit regression to a pickle file, performs a stratified k-fold cross
    validation, and saves results from the cross validation to a csv file.
    --------------------
    Inputs:
    covars : array of shape (n_samples, n_covariates)
        Values of covariates for training the classifier.
    ys : array of shape (n_samples,) or (n_samples, 1)
        True target variable values to predict with the classifier.
    num_folds : int
        Number of folds for performing cross validation.
    pickle_file : string
        Name of .pkl file to save pickle file of classifier.
    cv_results_file : string
        Name of .csv file to save cv results.
    """
    # Define paths to save files
    path_to_this_file = os.path.abspath(".")
    code_dir = (
        path_to_this_file.split("synthetic_afc_tutorial", 1)[0]
        + "synthetic_afc_tutorial/code"
    )
    # Train classifier
    logreg = LogisticRegression(solver="newton-cg").fit(covars, ys)
    # Save classifier to file
    with open(f"{code_dir}/{pickle_file}", "wb") as f:
        pickle.dump(logreg, f)
    # Perform 10-fold cross validation, saving metrics for each estimation:
    # Accuracy
    # Precision
    # Recall
    # F1 score
    # AUROC
    # False negative rate (added later because it's based on recall)
    # Define all scorers
    scoring = {
        "accuracy": "accuracy",
        "precision": "precision",
        "recall": "recall",
        "specificity": spec_scorer,
        "f1": "f1",
        "auroc": "roc_auc",
    }
    # Initialize estimator
    estimator = LogisticRegression(solver="newton-cg")
    # Perform cross validation
    cv_results = cross_validate(
        estimator, covars, ys, cv=num_folds, scoring=scoring, n_jobs=-1
    )
    # Create dataframe from cv_results
    metrics = ["accuracy", "precision", "recall", "specificity", "f1", "auroc"]
    metric_labels = [f"test_{metric}" for metric in metrics]
    scores = np.array([cv_results[metric] for metric in metric_labels]).T
    scores_df = pd.DataFrame(scores, columns=metrics)
    # Save dataframe to csv
    scores_df.to_csv(f"{code_dir}/{cv_results_file}", index=False)
    return


# Train classifier to predict target variable from all covariates (defined in params.py)
kfold_logreg(
    covars=covars,
    ys=ys,
    num_folds=10,
    pickle_file="fit_classifier.pkl",
    cv_results_file="cv_results.csv",
)

# If the target variable is a condition diagnosis and the list of covariates contains
# variables for the same condition diagnosis, run another classifier without those
# covariates
# Check if target variable contains a condition diagnosis
diags = ["hyp", "diab", "ckd"]
diag_target_var = False
for diag in diags:
    if diag in target_variable:
        diag_target_var = diag
if diag_target_var:
    alt_covars = covariates.copy()
    # Remove covariates with same condition diagnosis as target variable
    diag_covars = [var for var in alt_covars if diag_target_var in var]
    [alt_covars.remove(var) for var in diag_covars]
    # Train a new classifier if some covariates were removed
    if diag_covars:
        kfold_logreg(
            covars=synth_df[alt_covars],
            ys=synth_df[target_variable],
            num_folds=10,
            pickle_file="fit_classifier_2.pkl",
            cv_results_file="cv_results_2.csv",
        )
