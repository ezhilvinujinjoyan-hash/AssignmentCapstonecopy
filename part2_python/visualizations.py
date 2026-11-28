"""Generate saved Matplotlib figures from the engineered dataset."""
from pathlib import Path
import logging
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
logger = logging.getLogger(__name__)

def create_figures(df: pd.DataFrame, output_dir: str | Path) -> list[Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    def finish(fig, name):
        path = output_dir / name
        fig.tight_layout()
        fig.savefig(path, dpi=160, bbox_inches="tight")
        plt.close(fig)
        logger.info("Figure saved successfully: %s", path)
        saved.append(path)
    # 1. Hourly demand profile
    hourly = df.groupby("hour")["traffic_volume"].mean()
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(hourly.index, hourly.values, marker="o")
    ax.set(title="Average Traffic Volume by Hour", xlabel="Hour of day", ylabel="Vehicles per hour")
    ax.set_xticks(range(24)); ax.grid(alpha=.25)
    finish(fig, "traffic_by_hour.png")
    # 2. Weekday/weekend
    weekly = df.groupby("is_weekend")["traffic_volume"].mean().rename(index={0:"Weekday",1:"Weekend"})
    fig, ax = plt.subplots(figsize=(7, 5))
    weekly.plot(kind="bar", ax=ax)
    ax.set(title="Average Traffic: Weekday vs Weekend", xlabel="", ylabel="Vehicles per hour")
    ax.tick_params(axis="x", rotation=0); ax.grid(axis="y", alpha=.25)
    finish(fig, "weekday_vs_weekend.png")
    # 3. Weather relationship
    weather = df.groupby("weather_main")["traffic_volume"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(10, 6))
    weather.plot(kind="barh", ax=ax)
    ax.set(title="Average Traffic by Main Weather Condition", xlabel="Vehicles per hour", ylabel="Weather")
    ax.grid(axis="x", alpha=.25)
    finish(fig, "traffic_by_weather.png")
    # 4. Temperature scatter
    sample = df.sample(min(5000, len(df)), random_state=42)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(sample["temp_c"], sample["traffic_volume"], alpha=.22, s=9)
    ax.set(title="Temperature vs Traffic Volume", xlabel="Temperature (°C)", ylabel="Vehicles per hour")
    ax.grid(alpha=.2)
    finish(fig, "temperature_vs_traffic.png")
    return saved
