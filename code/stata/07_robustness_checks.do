********************************************************************************
* Robustness checks
*
* These checks alternate the control variables and re-estimate the main and
* mechanism models.
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/07_robustness_checks.log", replace text

use "${OUTPUT_DIR}/analysis_working_file.dta", clear
xtset country_id year

capture which xtabond2
if _rc {
    display as error "xtabond2 is required. Install in Stata with: ssc install xtabond2"
    exit 499
}

* Direct effect: log export change only.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq d_ln_exportsmilliondollar, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar) ///
    nolevel robust small orthogonal
estimates store robust_direct_ln_exports

* Direct effect: raw export change as a scale-sensitivity check.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq d_exportsmilliondollar, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 4) collapse) ///
    iv(d_exportsmilliondollar) ///
    nolevel robust small orthogonal
estimates store robust_direct_raw_exports

* Direct effect: capital formation only.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 4) collapse) ///
    iv(capitalformation) ///
    nolevel robust small orthogonal
estimates store robust_direct_capital

* Capital-channel model: log export change only.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/2).gcpri_std ///
    L(0/1).gcpri_std_sq L(0/2).gcpri_std_capital ///
    d_ln_exportsmilliondollar, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq gcpri_std_capital, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar) ///
    nolevel robust small orthogonal
estimates store robust_capital_ln_exports

* Capital-channel model: capital only.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/2).gcpri_std ///
    L(0/1).gcpri_std_sq L(0/2).gcpri_std_capital ///
    capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq gcpri_std_capital, lag(2 4) collapse) ///
    iv(capitalformation) ///
    nolevel robust small orthogonal
estimates store robust_capital_capital

* Export-channel model: capital only.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/2).gcpri_std ///
    L(0/1).gcpri_std_sq L(0/2).gcpri_x_dlnexp ///
    capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq gcpri_x_dlnexp, lag(2 4) collapse) ///
    iv(capitalformation) ///
    nolevel robust small orthogonal
estimates store robust_exports_capital

* Export-channel model: log export change only.
xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/2).gcpri_std ///
    L(0/1).gcpri_std_sq L(0/2).gcpri_x_dlnexp ///
    d_ln_exportsmilliondollar, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq gcpri_x_dlnexp, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar) ///
    nolevel robust small orthogonal
estimates store robust_exports_ln_exports

log close
