"""Feature engineering with Pandas and NumPy."""
from __future__ import annotations
import logging
import numpy as np
import pandas as pd
logger = logging.getLogger(__name__)

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Before feature engineering: %d rows x %d columns", *df.shape)
    out = df.copy()
    dt = pd.to_datetime(out["date_time"])
    out["hour"] = dt.dt.hour
    out["day_of_week"] = dt.dt.dayofweek
    out["day_name"] = dt.dt.day_name()
    out["month"] = dt.dt.month
    out["year"] = dt.dt.year
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)
    out["is_holiday"] = (out["holiday"].fillna("None") != "None").astype(int)
    out["hour_sin"] = np.sin(2 * np.pi * out["hour"] / 24)
    out["hour_cos"] = np.cos(2 * np.pi * out["hour"] / 24)
    out["dow_sin"] = np.sin(2 * np.pi * out["day_of_week"] / 7)
    out["dow_cos"] = np.cos(2 * np.pi * out["day_of_week"] / 7)
    out["temp_c"] = out["temp"] - 273.15
    out["is_rain"] = (out["rain_1h"] > 0).astype(int)
    out["is_snow"] = (out["snow_1h"] > 0).astype(int)
    out["is_low_visibility"] = out["weather_main"].isin(
        ["Fog", "Mist", "Haze", "Smoke", "Squall"]
    ).astype(int)
    # Robust min-max scaling; avoid divide-by-zero for constant columns.
    for col in ["temp", "clouds_all", "rain_1h"]:
        lo, hi = out[col].min(), out[col].max()
        out[f"{col}_scaled"] = (out[col] - lo) / (hi - lo) if hi > lo else 0.0
        logger.debug("%s scaling min=%s max=%s", col, lo, hi)
    # The Part 2 threshold is explicitly specified in the assignment.
    out["traffic_category"] = np.select(
        [out["traffic_volume"] < 4500, out["traffic_volume"] <= 5500],
        ["Low", "Medium"], default="High"
    )
    # Part 3 quartile target; keep separate from the Part 2 traffic category.
    q1, q2, q3 = out["traffic_volume"].quantile([.25, .50, .75]).values
    out["congestion_category"] = np.select(
        [out["traffic_volume"] <= q1, out["traffic_volume"] <= q2,
         out["traffic_volume"] <= q3],
        ["Low", "Medium", "High"], default="Severe"
    )
    logger.debug("Traffic quartiles for Part 3 target: Q1=%.3f Q2=%.3f Q3=%.3f", q1, q2, q3)
    logger.info("After feature engineering: %d rows x %d columns", *out.shape)
    return out
