"""
Build the country-year panel dataset used by the Stata analysis.

This script starts from a merged country-year Excel file and prepares the
processed panel used by the empirical models.

Raw data are not included in this repository. Place a compatible file at:
    data/raw/climate_growth_panel_raw.xlsx

Expected source columns:
    Year, Country, GCPRI, GDP(million dollar), GDP Growth(%),
    Exports(million dollar), Capital formation, LTD, HTD, ERD, EED
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "climate_growth_panel_raw.xlsx"
METADATA_DIR = PROJECT_ROOT / "data" / "metadata"
EXCLUSION_FILE = METADATA_DIR / "excluded_countries.txt"
GROUP_FILE = METADATA_DIR / "country_groups.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "panel_final.csv"
STATA_VARIABLE_LIMIT = 32


COLUMN_MAP = {
    "Year": "year",
    "Country": "country",
    "GCPRI": "gcpri",
    "GDP(million dollar)": "gdpmilliondollar",
    "GDP Growth(%)": "gdpgrowth",
    "Exports(million dollar)": "exportsmilliondollar",
    "Capital formation": "capitalformation",
    "LTD": "ltd",
    "HTD": "htd",
    "ERD": "erd",
    "EED": "eed",
}

NUMERIC_COLUMNS = [
    "year",
    "gcpri",
    "gdpmilliondollar",
    "gdpgrowth",
    "exportsmilliondollar",
    "capitalformation",
    "ltd",
    "htd",
    "erd",
    "eed",
]

INTERPOLATE_COLUMNS = [
    "exportsmilliondollar",
    "capitalformation",
]

REQUIRED_NONMISSING_COLUMNS = [
    "gcpri",
    "gdpmilliondollar",
    "gdpgrowth",
    "exportsmilliondollar",
    "capitalformation",
    "ltd",
    "htd",
    "erd",
    "eed",
]

LOG_LEVEL_COLUMNS = {
    "gdpmilliondollar": "ln_gdpmilliondollar",
    "exportsmilliondollar": "ln_exportsmilliondollar",
}


def read_panel(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Could not find {path}. Place the raw merged panel there first."
        )

    df = pd.read_excel(path)
    df.columns = df.columns.astype(str).str.strip()
    missing = sorted(set(COLUMN_MAP) - set(df.columns))
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    df = df.rename(columns=COLUMN_MAP)
    df = df[list(COLUMN_MAP.values())].copy()

    for col in NUMERIC_COLUMNS:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .replace({"nan": np.nan, "None": np.nan})
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["country"] = df["country"].astype(str).str.strip()
    return df


def read_excluded_countries(path: Path) -> set[str]:
    """Read optional sample exclusions from a one-country-per-line file."""

    if not path.exists():
        return set()

    excluded = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        country = line.strip()
        if country and not country.startswith("#"):
            excluded.add(country)
    return excluded


def read_country_groups(path: Path) -> dict[str, str]:
    """Read optional country group metadata.

    Expected CSV columns:
        country, group
    """

    if not path.exists():
        return {}

    groups = pd.read_csv(path)
    groups.columns = groups.columns.astype(str).str.strip()
    required = {"country", "group"}
    missing = sorted(required - set(groups.columns))
    if missing:
        raise ValueError(f"Missing expected country-group columns: {missing}")

    groups["country"] = groups["country"].astype(str).str.strip()
    groups["group"] = groups["group"].astype(str).str.strip().str.lower()

    allowed = {"developed", "developing"}
    invalid = sorted(set(groups["group"]) - allowed)
    if invalid:
        raise ValueError(f"Unsupported country groups: {invalid}")

    if groups["country"].duplicated().any():
        duplicates = sorted(groups.loc[groups["country"].duplicated(), "country"])
        raise ValueError(f"Duplicate country-group definitions: {duplicates}")

    return dict(zip(groups["country"], groups["group"]))


def interpolate_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Fill small within-country gaps by linear interpolation.

    Interpolation is limited to selected economic controls and only fills gaps
    inside an observed country series. Leading and trailing missing values are
    left untouched.
    """

    df = df.sort_values(["country", "year"]).reset_index(drop=True)

    df[INTERPOLATE_COLUMNS] = (
        df.groupby("country", group_keys=False)[INTERPOLATE_COLUMNS]
        .apply(lambda group: group.interpolate(method="linear", limit_area="inside"))
    )
    return df


def add_log_level_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Log-transform positive level variables used for scale diagnostics.

    Growth rates, standardized indexes, and first differences are not logged
    directly because they can be zero or negative. Export changes are measured
    as the within-country difference of log exports instead.
    """

    for source, target in LOG_LEVEL_COLUMNS.items():
        nonpositive = df[source].notna() & (df[source] <= 0)
        if nonpositive.any():
            bad_rows = df.loc[nonpositive, ["country", "year", source]]
            raise ValueError(
                f"{source} must be positive before log transformation:\n"
                + bad_rows.to_string(index=False)
            )
        df[target] = np.log(df[source])

    df["d_ln_exportsmilliondollar"] = df.groupby("country")[
        "ln_exportsmilliondollar"
    ].diff()
    return df


def add_derived_variables(
    df: pd.DataFrame,
    excluded_countries: set[str] | None = None,
    country_groups: dict[str, str] | None = None,
) -> pd.DataFrame:
    excluded_countries = excluded_countries or set()
    country_groups = country_groups or {}

    df = df.sort_values(["country", "year"]).reset_index(drop=True)

    if excluded_countries:
        df = df[~df["country"].isin(excluded_countries)].copy()
    df = df.sort_values(["country", "year"]).reset_index(drop=True)

    df = add_log_level_variables(df)

    # Standardize the climate-risk index on the analysis sample.
    df["gcpri_std"] = (df["gcpri"] - df["gcpri"].mean()) / df["gcpri"].std(ddof=1)

    df["gcpri_std_sq"] = df["gcpri_std"] ** 2
    df["d_exportsmilliondollar"] = df.groupby("country")[
        "exportsmilliondollar"
    ].diff()

    df["gcpri_std_capital"] = df["gcpri_std"] * df["capitalformation"]
    df["gcpri_x_dlnexp"] = (
        df["gcpri_std"] * df["d_ln_exportsmilliondollar"]
    )

    if country_groups:
        group = df["country"].map(country_groups)
        missing_groups = sorted(df.loc[group.isna(), "country"].unique())
        if missing_groups:
            raise ValueError(
                "Missing country-group definitions for: "
                + ", ".join(missing_groups)
            )
        df["developed"] = (group == "developed").astype(int)
        df["developing"] = (group == "developing").astype(int)
    else:
        df["developed"] = np.nan
        df["developing"] = np.nan

    return df


def validate_panel(df: pd.DataFrame, require_groups: bool = False) -> None:
    too_long = [col for col in df.columns if len(col) > STATA_VARIABLE_LIMIT]
    if too_long:
        raise ValueError(
            "Variable names exceed Stata's 32-character limit: " + str(too_long)
        )

    missing_counts = df[REQUIRED_NONMISSING_COLUMNS].isna().sum()
    if missing_counts.any():
        raise ValueError(
            "Missing values remain in required variables:\n"
            + missing_counts[missing_counts > 0].to_string()
        )

    if df.duplicated(["country", "year"]).any():
        duplicates = df.loc[
            df.duplicated(["country", "year"], keep=False), ["country", "year"]
        ]
        raise ValueError(
            "Duplicate country-year observations found:\n"
            + duplicates.to_string(index=False)
        )

    full_years = set(df["year"].unique())
    years_by_country = df.groupby("country")["year"].apply(set)
    incomplete = [
        country for country, years in years_by_country.items() if years != full_years
    ]
    if incomplete:
        raise ValueError(
            "Panel is not balanced. Check countries: " + ", ".join(incomplete)
        )

    has_groups = df[["developed", "developing"]].notna().all().all()
    if require_groups or has_groups:
        invalid_group_rows = df[(df["developed"] + df["developing"]) != 1]
        if not invalid_group_rows.empty:
            bad_countries = sorted(invalid_group_rows["country"].unique())
            raise ValueError(
                "Country groups must be mutually exclusive and exhaustive. "
                f"Check: {bad_countries}"
            )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the processed climate-growth panel dataset."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=RAW_FILE,
        help=f"Path to raw merged panel Excel file. Default: {RAW_FILE}",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_FILE,
        help=f"Path for processed CSV output. Default: {OUTPUT_FILE}",
    )
    parser.add_argument(
        "--exclude-file",
        type=Path,
        default=EXCLUSION_FILE,
        help=(
            "Optional one-country-per-line sample exclusion file. "
            f"Default: {EXCLUSION_FILE}"
        ),
    )
    parser.add_argument(
        "--group-file",
        type=Path,
        default=GROUP_FILE,
        help=(
            "Optional country group mapping CSV with columns country,group. "
            f"Default: {GROUP_FILE}"
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    excluded_countries = read_excluded_countries(args.exclude_file)
    country_groups = read_country_groups(args.group_file)

    panel = read_panel(args.input)
    panel = interpolate_missing_values(panel)
    panel = add_derived_variables(panel, excluded_countries, country_groups)
    validate_panel(panel, require_groups=bool(country_groups))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(args.output, index=False)

    print(f"Saved processed panel to {args.output}")
    print(
        f"Rows: {len(panel)}, countries: {panel['country'].nunique()}, "
        f"years: {int(panel['year'].min())}-{int(panel['year'].max())}"
    )


if __name__ == "__main__":
    main()
