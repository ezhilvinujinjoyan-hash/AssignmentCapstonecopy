"""Command-line traffic insights tool."""
from __future__ import annotations
import argparse
import logging
from pathlib import Path
import sys
import pandas as pd
# Allow this script to be run directly from the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from logger_config import configure_logging
logger = logging.getLogger(__name__)

def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date_time"])
    required = {"date_time", "traffic_volume", "weather_main"}
    if not required.issubset(df.columns):
        raise ValueError(f"Dataset missing required fields: {required - set(df.columns)}")
    return df

def main():
    parser = argparse.ArgumentParser(description="Traffic intelligence CLI")
    repo_root = Path(__file__).resolve().parents[2]
    parser.add_argument("--data", default=str(repo_root / "data/processed/traffic_features.csv"))
    sub = parser.add_subparsers(dest="command", required=True)
    bydate = sub.add_parser("date", help="Query one calendar date")
    bydate.add_argument("date", help="YYYY-MM-DD")
    sub.add_parser("peak", help="Show highest average traffic hours")
    sub.add_parser("weekend", help="Compare weekday and weekend averages")
    sub.add_parser("recommend", help="Recommend historically quieter weekday hours")
    args = parser.parse_args()
    configure_logging(Path(__file__).resolve().parents[1] / "logs" / "cli.log")
    logger.info("CLI command invoked: %s | arguments=%s", args.command, vars(args))
    try:
        df = load_data(args.data)
        if args.command == "date":
            day = pd.to_datetime(args.date, format="%Y-%m-%d", errors="raise").date()
            result = df[df.date_time.dt.date == day]
            if result.empty:
                print(f"No records found for {day}.")
            else:
                print(f"{day}: {len(result)} hourly records; mean traffic={result.traffic_volume.mean():.0f}; max={result.traffic_volume.max():.0f}.")
        elif args.command == "peak":
            hours = df.assign(hour=df.date_time.dt.hour).groupby("hour").traffic_volume.mean().nlargest(5)
            print("Five busiest average hours:")
            for hour, value in hours.items(): print(f"{hour:02d}:00 — {value:.0f} vehicles/hour")
        elif args.command == "weekend":
            weekend = df.assign(is_weekend=df.date_time.dt.dayofweek >= 5).groupby("is_weekend").traffic_volume.mean()
            print(f"Weekday average: {weekend.get(False, float('nan')):.0f}; weekend average: {weekend.get(True, float('nan')):.0f} vehicles/hour.")
        elif args.command == "recommend":
            weekday = df[df.date_time.dt.dayofweek < 5].assign(hour=lambda x: x.date_time.dt.hour)
            profile = weekday.groupby("hour").traffic_volume.mean().sort_values()
            best = profile.head(3)
            windows = ", ".join(f"{h:02d}:00 ({v:.0f}/hr)" for h, v in best.items())
            print("Historically quieter weekday hours: " + windows + ". Consider these windows, subject to live conditions.")
    except (ValueError, OSError, pd.errors.ParserError) as exc:
        logger.error("Invalid input or application error: %s", exc)
        raise SystemExit(2)

if __name__ == "__main__":
    main()
