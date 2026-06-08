********************************************************************************
* Panel setup and variable construction
*
* This script validates the processed panel and prepares it for estimation.
* Derived variables are created by the Python preprocessing script so the
* modeling code has a single source of data-management truth.
********************************************************************************

version 17
set more off

capture log close
log using "${OUTPUT_DIR}/02_panel_setup_and_variables.log", replace text

use "${OUTPUT_DIR}/imported_panel.dta", clear

* Encode country names for panel commands.
capture confirm variable country_id
if _rc {
    encode country, gen(country_id)
}

xtset country_id year

* Required variables produced by the Python preprocessing script.
foreach var in ln_gdpmilliondollar ln_exportsmilliondollar ///
    d_ln_exportsmilliondollar d_exportsmilliondollar ///
    gcpri_std gcpri_std_sq gcpri_std_capital ///
    gcpri_x_dlnexp {
    capture confirm variable `var'
    if _rc {
        display as error "Missing required processed variable: `var'"
        exit 459
    }
}

* Clean, mutually exclusive development-status indicators.
capture confirm variable developed
if _rc {
    capture confirm file "${ROOT}/data/metadata/country_groups.csv"
    if _rc {
        display as error "Missing country_groups.csv. Provide country group metadata before running group analyses."
        exit 601
    }

    preserve
    import delimited "${ROOT}/data/metadata/country_groups.csv", clear varnames(1)
    tempfile country_groups
    save `country_groups'
    restore

    merge m:1 country using `country_groups', keep(master match) nogen
    gen developed = group == "developed"
    gen developing = group == "developing"
    drop group
}

capture confirm variable developing
if _rc {
    display as error "Missing developing indicator. Check country group metadata."
    exit 459
}

assert developed + developing == 1

* Balanced panel check for the analysis sample.
quietly levelsof country, local(countries)
local n_countries : word count `countries'
quietly levelsof year, local(years)
local n_years : word count `years'
local expected = `n_countries' * `n_years'
display as text "Countries: `n_countries'"
display as text "Years: `n_years'"
display as text "Rows: " _N
assert _N == `expected'

save "${OUTPUT_DIR}/analysis_working_file.dta", replace

log close
