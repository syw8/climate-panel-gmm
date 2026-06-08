"""
Generate a small simulated panel dataset for testing the preprocessing pipeline.

The generated file matches the expected input schema but contains synthetic
values. It is useful for demonstrating the workflow without sharing private or
licensed data.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "raw" / "climate_growth_panel_raw.xlsx"
DEFAULT_METADATA_DIR = PROJECT_ROOT / "data" / "metadata"

COUNTRIES = [f"Country{i:02d}" for i in range(1, 25)]


def build_example_panel(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []

    for country in COUNTRIES:
        base_gdp = rng.uniform(80_000, 5_000_000)
        base_exports = rng.uniform(10_000, 900_000)
        country_risk = rng.uniform(8, 28)

        for year in range(1993, 2024):
            t = year - 1993
            gcpri = max(0, country_risk + 0.08 * t + rng.normal(0, 2.2))
            gdpgrowth = 3.5 - 0.05 * gcpri + rng.normal(0, 2.0)
            gdpmilliondollar = base_gdp * ((1.025 + gdpgrowth / 100) ** t)
            exportsmilliondollar = base_exports * (1.03**t) + rng.normal(0, 4000)
            capitalformation = 18 + rng.normal(0, 3.0) + 0.03 * t
            ltd = max(0, 20 + rng.normal(0, 5))
            htd = max(0, 18 + 0.1 * t + rng.normal(0, 4))
            erd = max(0, 5 + rng.normal(0, 2))
            eed = max(0, 6 + rng.normal(0, 2))

            rows.append(
                {
                    "Year": year,
                    "Country": country,
                    "GCPRI": round(gcpri, 2),
                    "GDP(million dollar)": round(gdpmilliondollar, 2),
                    "GDP Growth(%)": round(gdpgrowth, 2),
                    "Exports(million dollar)": round(exportsmilliondollar, 2),
                    "Capital formation": round(capitalformation, 2),
                    "LTD": round(ltd, 4),
                    "HTD": round(htd, 4),
                    "ERD": round(erd, 4),
                    "EED": round(eed, 4),
                }
            )

    df = pd.DataFrame(rows)

    # Add a few small gaps so the interpolation step is exercised.
    gap_mask = (
        ((df["Country"] == "Country04") & (df["Year"].isin([2001, 2002])))
        | ((df["Country"] == "Country09") & (df["Year"] == 2008))
        | ((df["Country"] == "Country22") & (df["Year"] == 2015))
    )
    df.loc[gap_mask, ["Exports(million dollar)", "Capital formation"]] = np.nan
    return df


def write_example_metadata(metadata_dir: Path) -> None:
    metadata_dir.mkdir(parents=True, exist_ok=True)

    excluded = metadata_dir / "excluded_countries.txt"
    excluded.write_text("Country23\nCountry24\n", encoding="utf-8")

    groups = []
    for country in COUNTRIES[:12]:
        groups.append({"country": country, "group": "developed"})
    for country in COUNTRIES[12:22]:
        groups.append({"country": country, "group": "developing"})

    pd.DataFrame(groups).to_csv(metadata_dir / "country_groups.csv", index=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a simulated climate-growth panel dataset."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Path for simulated Excel output. Default: {DEFAULT_OUTPUT}",
    )
    parser.add_argument(
        "--metadata-dir",
        type=Path,
        default=DEFAULT_METADATA_DIR,
        help=f"Path for simulated metadata files. Default: {DEFAULT_METADATA_DIR}",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    df = build_example_panel()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(args.output, index=False)
    write_example_metadata(args.metadata_dir)

    print(f"Saved example raw panel to {args.output}")
    print(f"Saved example metadata to {args.metadata_dir}")
    print(
        f"Rows: {len(df)}, countries: {df['Country'].nunique()}, "
        f"years: {int(df['Year'].min())}-{int(df['Year'].max())}"
    )


if __name__ == "__main__":
    main()
