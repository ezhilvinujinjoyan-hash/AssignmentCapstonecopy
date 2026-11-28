"""Travel-time recommendation based on historical average traffic."""
from pathlib import Path
import pandas as pd
BASE=Path(__file__).resolve().parent
DATA=BASE.parent/"data"/"processed"/"traffic_features.csv"
def recommend(day_type="weekday", weather=None, top_n=3):
    df=pd.read_csv(DATA,parse_dates=["date_time"])
    df["hour"]=df.date_time.dt.hour
    df["day_type"]=df.date_time.dt.dayofweek.map(lambda d:"weekend" if d>=5 else "weekday")
    if day_type not in {"weekday","weekend"}: raise ValueError("day_type must be weekday or weekend")
    sub=df[df.day_type.eq(day_type)]
    if weather: sub=sub[sub.weather_main.eq(weather)]
    if sub.empty: raise ValueError("No matching historical records for these filters")
    best=sub.groupby("hour").traffic_volume.mean().sort_values().head(top_n)
    return [{"hour":int(h),"mean_vehicles_per_hour":round(float(v),1)} for h,v in best.items()]
if __name__=="__main__":
    print(recommend())
