# Methodology Notes

This project separates data preparation from estimation: Python builds the
country-year panel, and Stata runs diagnostics, Difference GMM models,
mechanism tests, robustness checks, and heterogeneity analysis.

Key preprocessing choices:

- Selected within-country gaps in exports and capital formation are filled by
  linear interpolation, limited to interior missing values.
- GDP and export levels are log-transformed because they are positive scale
  variables. Growth rates, standardized indexes, and raw first differences are
  not logged directly.
- The climate-risk index is standardized on the analysis sample. The nonlinear
  term and mechanism interactions use this standardized scale.
- The main export-channel measure is the first difference of log exports; raw
  export changes are retained as a scale-sensitivity check.

The GMM scripts use collapsed lag ranges to limit instrument proliferation.
Smaller estimation samples are expected because differencing and lag structures
remove early observations.
