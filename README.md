# Climate Risk and Economic Growth: Research Code

Research code for a cross-country panel project on climate physical risk and
economic growth. The repository focuses on a reproducible workflow: Python data
preparation followed by Stata panel diagnostics and dynamic panel estimation.

The original research dataset is not included because of data-sharing and
licensing restrictions. Generated outputs are also excluded to keep the
repository lightweight. The synthetic data generator is provided for workflow
testing only; simulated data should not be interpreted as empirical evidence.

## Project Structure

```text
code/
  python/
    00_generate_example_data.py
    01_build_panel_dataset.py
  stata/
    00_run_all.do
    01_setup_and_import.do
    02_panel_setup_and_variables.do
    03_descriptive_diagnostics.do
    04_stationarity_tests.do
    05_main_gmm_models.do
    06_mechanism_tests.do
    07_robustness_checks.do
    08_heterogeneity_analysis.do
docs/
  data_dictionary.md
  methodology_notes.md
outputs/
```

## Quick Start

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Generate a small simulated dataset, then run the preprocessing script:

```bash
python code/python/00_generate_example_data.py
python code/python/01_build_panel_dataset.py
```

With a private dataset, place a compatible raw panel at:

```text
data/raw/climate_growth_panel_raw.xlsx
```

Optional metadata files can be placed under `data/metadata/`:

```text
excluded_countries.txt
country_groups.csv
```

`excluded_countries.txt` applies sample exclusions. `country_groups.csv` is
needed for the full Stata pipeline because the workflow includes heterogeneity
analysis. Expected input columns are listed in `docs/data_dictionary.md`.

```bash
python code/python/01_build_panel_dataset.py
```

Run the Stata analysis pipeline from the repository root:

```stata
ssc install xtabond2, replace
do code/stata/00_run_all.do
```

## Workflow Covered

- Country-year panel construction
- Linear interpolation for small within-country gaps
- Standardized, squared, lagged, differenced, log-scale, and interaction variables
- Descriptive statistics, correlation matrix, and VIF diagnostics
- Panel unit-root checks
- Difference GMM estimation
- Export and capital-formation mechanism tests
- Robustness checks with alternative controls
- Heterogeneity analysis by development status

See `docs/methodology_notes.md` for concise modeling notes.

## License

All rights reserved. This code is shared for portfolio and educational review
purposes only. See `LICENSE` for details.
