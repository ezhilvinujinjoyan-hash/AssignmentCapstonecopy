from pathlib import Path
import sqlite3, json
import pandas as pd, numpy as np
ROOT=Path(__file__).resolve().parents[2]
raw=pd.read_csv(ROOT/"data/raw/Metro_Interstate_Traffic_Volume.csv")
raw["date_time"]=pd.to_datetime(raw.date_time)
raw.to_sql("traffic",sqlite3.connect(ROOT/"part1_data_analytics/traffic.db"),if_exists="replace",index=False)
d=raw.copy()
traffic=d.traffic_volume
stats={"n":int(traffic.count()),"mean":float(traffic.mean()),"median":float(traffic.median()),
       "std_sample":float(traffic.std()),"variance_sample":float(traffic.var()),
       "min":int(traffic.min()),"max":int(traffic.max()),"range":int(traffic.max()-traffic.min()),
       "temp_traffic_pearson_r":float(d.temp.corr(traffic))}
year=d.assign(year=d.date_time.dt.year).groupby("year").traffic_volume.agg(["count","sum","mean"]).loc[2012:2017]
year["pct_change"]=year["sum"].pct_change()*100
stats["annual"]=year.reset_index().to_dict(orient="records")
d["congestion"]=d.traffic_volume>5500
d["clear"]=d.weather_main.eq("Clear")
d["high_temp"]=d.temp>292
n=len(d); pC=d.congestion.mean(); pClear=d.clear.mean(); pBoth=(d.congestion&d.clear).mean()
pClearGivenC=(d.clear&d.congestion).sum()/d.congestion.sum()
pHotGivenC=(d.high_temp&d.congestion).sum()/d.congestion.sum()
a=int((d.congestion&d.clear).sum()); b=int((~d.congestion&d.clear).sum())
c=int((d.congestion&d.weather_main.eq("Clouds")).sum()); e=int((~d.congestion&d.weather_main.eq("Clouds")).sum())
stats["probability"]={"n":n,"congestion_n":int(d.congestion.sum()),"p_congestion":float(pC),
 "p_clear":float(pClear),"p_congestion_and_clear":float(pBoth),
 "p_clear_given_congestion":float(pClearGivenC),"p_high_temp_given_congestion":float(pHotGivenC),
 "p_congestion_times_p_clear":float(pC*pClear),"independence_joint_difference":float(pBoth-pC*pClear),
 "clear_vs_clouds_odds_ratio":float((a/b)/(c/e)),"clear_congested":a,"clear_not_congested":b,
 "clouds_congested":c,"clouds_not_congested":e}
weather=d.groupby("weather_main").traffic_volume.agg(["mean","count"]).sort_values("mean")
stats["weather_means"]=weather.reset_index().to_dict(orient="records")
holiday=d[d.holiday.isin(["New Years Day","Labor Day"]) & d.date_time.dt.year.between(2015,2017)]
stats["holiday"]=holiday.groupby([holiday.date_time.dt.year, "holiday"]).agg(records=("temp","size"),
 mean_temp_K=("temp","mean"),mean_traffic=("traffic_volume","mean")).reset_index().to_dict(orient="records")
out=ROOT/"part1_data_analytics/statistics"
out.mkdir(exist_ok=True)
(out/"part1_results.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
year.to_csv(out/"annual_traffic_2012_2017.csv")
weather.to_csv(out/"average_traffic_by_weather.csv")
print(json.dumps(stats,indent=2))
