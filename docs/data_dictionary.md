# Data Dictionary

The working dataset is a country-year panel.

## Required Input Columns

| Column | Description |
| --- | --- |
| `Year` | Calendar year |
| `Country` | Country name |
| `GCPRI` | Global Climate Physical Risk Index |
| `GDP(million dollar)` | GDP in million US dollars |
| `GDP Growth(%)` | Real GDP growth rate |
| `Exports(million dollar)` | Exports of goods and services in million US dollars |
| `Capital formation` | Gross fixed capital formation as a percentage of GDP |
| `LTD` | Extreme low-temperature days index |
| `HTD` | Extreme high-temperature days index |
| `ERD` | Extreme rainfall days index |
| `EED` | Extreme drought days index |

## Processed Variables

| Variable | Description |
| --- | --- |
| `year` | Calendar year |
| `country` | Country name |
| `gcpri` | Climate physical risk index |
| `gdpmilliondollar` | GDP in million US dollars |
| `ln_gdpmilliondollar` | Natural log of GDP in million US dollars |
| `gdpgrowth` | Real GDP growth rate |
| `exportsmilliondollar` | Exports in million US dollars |
| `ln_exportsmilliondollar` | Natural log of exports in million US dollars |
| `capitalformation` | Gross fixed capital formation as a percentage of GDP |
| `gcpri_std` | Standardized GCPRI |
| `gcpri_std_sq` | Squared standardized GCPRI |
| `d_ln_exportsmilliondollar` | Within-country first difference of log exports |
| `d_exportsmilliondollar` | Raw first difference of exports, used as a scale-sensitivity check |
| `gcpri_std_capital` | Interaction between standardized GCPRI and capital formation |
| `gcpri_x_dlnexp` | Interaction between standardized GCPRI and first-differenced log exports |
| `developed` | Indicator for developed-country sample |
| `developing` | Indicator for developing-country sample |
