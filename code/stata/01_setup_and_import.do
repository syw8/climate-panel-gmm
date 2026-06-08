********************************************************************************
* Setup and import processed panel data
*
* Expected input:
*   data/processed/panel_final.csv
*
* The Python preprocessing script creates this file. Raw and processed data are
* not included in the public repository.
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/01_setup_and_import.log", replace text

import delimited "${DATA_DIR}/panel_final.csv", clear varnames(1) stringcols(2)

compress
describe
summarize year

save "${OUTPUT_DIR}/imported_panel.dta", replace

log close
