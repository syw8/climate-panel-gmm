********************************************************************************
* Run all Stata analysis scripts
*
* Run this file from the repository root:
*   cd "path/to/climate-growth-research-code"
*   do code/stata/00_run_all.do
*
* Data files are not included in this repository.
********************************************************************************

version 17
clear all
set more off

global ROOT "."
global DATA_DIR "${ROOT}/data/processed"
global OUTPUT_DIR "${ROOT}/outputs"

capture mkdir "${OUTPUT_DIR}"

do "${ROOT}/code/stata/01_setup_and_import.do"
do "${ROOT}/code/stata/02_panel_setup_and_variables.do"
do "${ROOT}/code/stata/03_descriptive_diagnostics.do"
do "${ROOT}/code/stata/04_stationarity_tests.do"
do "${ROOT}/code/stata/05_main_gmm_models.do"
do "${ROOT}/code/stata/06_mechanism_tests.do"
do "${ROOT}/code/stata/07_robustness_checks.do"
do "${ROOT}/code/stata/08_heterogeneity_analysis.do"

display as text "All scripts completed."

