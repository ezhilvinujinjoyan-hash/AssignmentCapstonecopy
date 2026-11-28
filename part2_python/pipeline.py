"""Validate, clean and persist the Metro Interstate traffic dataset."""
from __future__ import annotations
import argparse
import logging
from pathlib import Path
import pandas as pd
from logger_config import configure_logging

logger = logging.getLogger(__name__)
EXPECTED = {
    "holiday", "temp", "rain_1h", "snow_1h", "clouds_all",
    "weather_main", "weather_description", "date_time", "traffic_volume"
}

def load_raw(path: str | Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        logger.error("Unable to load raw CSV: %s", path, exc_info=True)
        raise
    missing = EXPECTED.difference(df.columns)
    if missing:
        raise ValueError(f"Schema validation failed; missing columns: {sorted(missing)}")
    logger.info("Raw dataset loaded successfully: %d rows x %d columns", *df.shape)
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    before = len(out)
    out["date_time"] = pd.to_datetime(out["date_time"], errors="coerce")
    invalid_dates = int(out["date_time"].isna().sum())
    if invalid_dates:
        out = out.dropna(subset=["date_time"])
        logger.warning("Dropped %d rows because date_time could not be parsed", invalid_dates)

    for col in ["weather_main", "weather_description"]:
        out[col] = out[col].astype("string").str.strip().str.title()
        out[col] = out[col].replace({"": pd.NA, "Nan": pd.NA, "None": pd.NA})
        missing_cat = int(out[col].isna().sum())
        if missing_cat:
            out[col] = out[col].fillna("Unknown")
            logger.warning("Imputed %d missing categorical values in %s as Unknown", missing_cat, col)

    # Blank holiday means a normal non-holiday observation, not an unknown holiday.
    holiday_missing = int(out["holiday"].isna().sum())
    out["holiday"] = out["holiday"].fillna("None").astype(str).str.strip()
    if holiday_missing:
        logger.info("Converted %d blank holiday entries to 'None' (ordinary days)", holiday_missing)

    duplicate_count = int(out.duplicated().sum())
    if duplicate_count:
        out = out.drop_duplicates()
        logger.warning("Dropped %d exact duplicate rows", duplicate_count)
    else:
        logger.info("Duplicate check: no exact duplicate rows found")

    # Coerce numeric fields and treat physically impossible sensor values.
    numeric = ["temp", "rain_1h", "snow_1h", "clouds_all", "traffic_volume"]
    for col in numeric:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    for col in numeric:
        invalid = out[col].isna()
        if col == "temp":
            invalid |= out[col] <= 0
        elif col in ("rain_1h", "snow_1h"):
            invalid |= out[col] < 0
        elif col == "clouds_all":
            invalid |= ~out[col].between(0, 100)
        elif col == "traffic_volume":
            invalid |= out[col] < 0
        n = int(invalid.sum())
        if n:
            out.loc[invalid, col] = pd.NA
            # Monthly median is used for weather/temperature sensors; global median
            # is a fallback for fields without a valid month-specific value.
            if col in ("temp", "rain_1h", "snow_1h"):
                month = out["date_time"].dt.month
                medians = out.groupby(month)[col].median()
                for month_num, median in medians.items():
                    mask = invalid & month.eq(month_num)
                    if mask.any() and pd.notna(median):
                        out.loc[mask, col] = median
                remaining = int(out[col].isna().sum())
                if remaining:
                    fallback = out[col].median()
                    out[col] = out[col].fillna(fallback)
            else:
                out[col] = out[col].fillna(out[col].median())
            logger.warning("Imputed %d invalid values in %s using monthly median where applicable", n, col)

    # Dataset-specific extreme rainfall sensor spike; >9,000 mm is physically implausible
    # for a one-hour record and explicitly cited as an example in the brief.
    extreme_rain = out["rain_1h"] > 9000
    n_rain = int(extreme_rain.sum())
    if n_rain:
        month = out["date_time"].dt.month
        medians = out.loc[~extreme_rain].groupby(month)["rain_1h"].median()
        for m, med in medians.items():
            mask = extreme_rain & month.eq(m)
            out.loc[mask, "rain_1h"] = med
        logger.warning("Replaced %d impossible rainfall spikes (>9000 mm/hour) with monthly medians", n_rain)

    # Cap rather than remove extreme but plausible numeric tails; retain observations.
    for col in ["rain_1h", "snow_1h"]:
        upper = out[col].quantile(0.999)
        mask = out[col] > upper
        n = int(mask.sum())
        if n:
            out.loc[mask, col] = upper
            logger.warning("Capped %d upper-tail outliers in %s at the 99.9th percentile", n, col)

    if out.empty:
        raise ValueError("No rows remain after cleaning")
    logger.info("Cleaning complete: %d rows remain (started with %d)", len(out), before)
    return out.sort_values("date_time").reset_index(drop=True)

def run_pipeline(input_path: str | Path, output_path: str | Path) -> pd.DataFrame:
    raw = load_raw(input_path)
    cleaned = clean_data(raw)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)
    logger.info("Saved cleaned dataset to %s (%d rows x %d columns)", output_path, *cleaned.shape)
    return cleaned

def main():
    parser = argparse.ArgumentParser(description="Clean Metro Interstate traffic data.")
    repo_root = Path(__file__).resolve().parents[1]
    parser.add_argument("--input", default=str(repo_root / "data/raw/Metro_Interstate_Traffic_Volume.csv"))
    parser.add_argument("--output", default=str(repo_root / "data/processed/traffic_clean.csv"))
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    log_path = Path(__file__).parent / "logs" / "pipeline.log"
    configure_logging(log_path, logging.DEBUG if args.debug else logging.INFO)
    try:
        run_pipeline(args.input, args.output)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        logger.error("Pipeline terminated: %s", exc, exc_info=True)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
