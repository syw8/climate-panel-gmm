********************************************************************************
* Descriptive statistics, correlation analysis, and multicollinearity checks
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/03_descriptive_diagnostics.log", replace text

use "${OUTPUT_DIR}/analysis_working_file.dta", clear
xtset country_id year

local model_vars gdpgrowth gcpri gcpri_std gcpri_std_sq ///
    gdpmilliondollar ln_gdpmilliondollar ///
    exportsmilliondollar ln_exportsmilliondollar ///
    d_exportsmilliondollar d_ln_exportsmilliondollar ///
    capitalformation gcpri_std_capital ///
    gcpri_x_dlnexp

* Descriptive statistics.
summarize `model_vars', detail

* Pairwise correlation matrix.
pwcorr `model_vars', sig star(0.05)

* Variance inflation factors from the scale-adjusted diagnostic model.
reg gdpgrowth gcpri_std gcpri_std_sq d_ln_exportsmilliondollar capitalformation
vif

* Alternative diagnostic with raw export changes.
reg gdpgrowth gcpri_std gcpri_std_sq d_exportsmilliondollar capitalformation
vif

log close
