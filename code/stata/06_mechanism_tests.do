********************************************************************************
* Mechanism tests: exports and capital formation channels
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/06_mechanism_tests.log", replace text

use "${OUTPUT_DIR}/analysis_working_file.dta", clear
xtset country_id year

capture which xtabond2
if _rc {
    display as error "xtabond2 is required. Install in Stata with: ssc install xtabond2"
    exit 499
}

* Capital formation channel.
* The interaction term captures whether the climate-risk effect changes with
* investment intensity. Lag ranges allow the channel to operate dynamically.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/2).gcpri_std ///
    L(0/1).gcpri_std_sq L(0/2).gcpri_std_capital ///
    d_ln_exportsmilliondollar capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq gcpri_std_capital, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar capitalformation) ///
    nolevel robust small orthogonal
estimates store mechanism_capital

* Export channel.
* The interaction term uses first-differenced log exports to focus on changes
* in trade exposure rather than time-invariant country-level export scale.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq L(0/2).gcpri_x_dlnexp ///
    d_ln_exportsmilliondollar capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq gcpri_x_dlnexp, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar capitalformation) ///
    nolevel robust small orthogonal
estimates store mechanism_exports

log close
