"""Simple feature-drift monitoring simulation with PASS/ALERT status."""
from pathlib import Path
import json, logging
import pandas as pd
logger=logging.getLogger(__name__)
BASE=Path(__file__).resolve().parents[1]
def main():
    logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    ref=pd.read_csv(BASE.parent/"data/processed/traffic_features.csv")
    # Simulated current batch: latest 10% of historical records.
    current=ref.tail(max(100,int(len(ref)*.1)))
    checks={}
    for col in ["temp","rain_1h","clouds_all","traffic_volume"]:
        ref_mean=float(ref[col].mean()); cur_mean=float(current[col].mean())
        relative=abs(cur_mean-ref_mean)/(abs(ref_mean)+1e-9)
        checks[col]={"reference_mean":ref_mean,"current_mean":cur_mean,"relative_mean_shift":relative,
                     "status":"ALERT" if relative>0.25 else "PASS"}
    overall="ALERT" if any(v["status"]=="ALERT" for v in checks.values()) else "PASS"
    result={"overall_status":overall,"checks":checks,"note":"Illustrative historical-window drift simulation; not a live production monitor."}
    out=BASE/"reports"/"monitoring_status.json"; out.write_text(json.dumps(result,indent=2))
    if overall=="ALERT": logger.warning("Monitoring status ALERT: investigate feature drift")
    else: logger.info("Monitoring status PASS: no configured drift threshold exceeded")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
