# Define synthetic cohort location
# Name of Nero project
synth_project = "som-nero-phi-sherrir-afc"
# Name of dataset
synth_cohort_dataset = "synth_afc"
# Names of table
synth_table = "synth_afc"

# Define variables for regression
target_variable = "has_hyp_2017"
covariates = [
    "age",
    "is_male",
    "county_SDI",
    "ICE",
    "is_hispanic",
    "is_nothispanic",
    "is_indian",
    "is_asian",
    "is_black",
    "is_islander",
    "is_white",
    "existing_hyp",
    "existing_diab",
    "existing_ckd",
]
# Define more descriptive labels corresponding to covariates
target_label = "2017 Hypertension Diagnosis"
covariate_labels = [
    "Age",
    "Sex",
    "SDI",
    "ICE",
    "Hispanic",
    "Not Hispanic",
    "American Indian",
    "Asian",
    "Black",
    "Pacific Islander",
    "White",
    "Existing Hypertension",
    "Existing Diabetes",
    "Existing CKD",
]
