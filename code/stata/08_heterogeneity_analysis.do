********************************************************************************
* Heterogeneity analysis by development status
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/08_heterogeneity_analysis.log", replace text

use "${OUTPUT_DIR}/analysis_working_file.dta", clear
xtset country_id year

capture which xtabond2
if _rc {
    display as error "xtabond2 is required. Install in Stata with: ssc install xtabond2"
    exit 499
}

* Developed-country subsample.
* preserve/restore keeps the full dataset intact while estimating each group
* model on its own subsample.
preserve
keep if developed == 1
xtset country_id year

xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq d_ln_exportsmilliondollar capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar capitalformation) ///
    nolevel robust small orthogonal
estimates store heterogeneity_developed
restore

* Developing-country subsample.
* The specification mirrors the developed-country model so coefficient patterns
* can be compared across groups.
preserve
keep if developing == 1
xtset country_id year

xtabond2 gdpgrowth L(1/2).gdpgrowth L(0/1).gcpri_std ///
    L(0/1).gcpri_std_sq d_ln_exportsmilliondollar capitalformation, ///
    gmm(L.gdpgrowth gcpri_std gcpri_std_sq, lag(2 4) collapse) ///
    iv(d_ln_exportsmilliondollar capitalformation) ///
    nolevel robust small orthogonal
estimates store heterogeneity_developing
restore

log close
