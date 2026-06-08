********************************************************************************
* Main Difference GMM models
*
* Models use xtabond2 with robust small-sample standard errors and orthogonal
* deviations.
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/05_main_gmm_models.log", replace text

use "${OUTPUT_DIR}/analysis_working_file.dta", clear
xtset country_id year

capture which xtabond2
if _rc {
    display as error "xtabond2 is required. Install in Stata with: ssc install xtabond2"
    exit 499
}

* Direct effect: baseline lag structure.
* The dependent variable enters dynamically, and climate-risk terms enter with
* contemporaneous and lagged values to capture delayed effects.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq d_ln_exportsmilliondollar capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar capitalformation) ///
    nolevel robust small orthogonal
estimates store direct_lag12

* Direct effect: extended lag structure.
* This specification checks whether the main pattern is sensitive to a longer
* lag window.
xtabond2 gdpgrowth L(1/5).gdpgrowth L(0/5).gcpri_std ///
    L(0/5).gcpri_std_sq d_ln_exportsmilliondollar capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 5) collapse) ///
    iv(d_ln_exportsmilliondollar capitalformation) ///
    nolevel robust small orthogonal
estimates store direct_lag15

log close
