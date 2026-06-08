********************************************************************************
* Panel unit-root / stationarity checks
*
* These tests were part of the empirical diagnostics. Exact options can be
* adjusted depending on Stata version and sample requirements.
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/04_stationarity_tests.log", replace text

use "${OUTPUT_DIR}/analysis_working_file.dta", clear
xtset country_id year

local unitroot_vars gdpgrowth gcpri gcpri_std gcpri_std_sq ///
    d_ln_exportsmilliondollar d_exportsmilliondollar capitalformation

foreach var of local unitroot_vars {
    display as text "LLC test for `var'"
    capture noisily xtunitroot llc `var', lags(aic 4)
    if _rc {
        display as error "LLC test failed for `var'; return code = " _rc
    }

    display as text "IPS test for `var'"
    capture noisily xtunitroot ips `var', lags(aic 4)
    if _rc {
        display as error "IPS test failed for `var'; return code = " _rc
    }
}

log close
