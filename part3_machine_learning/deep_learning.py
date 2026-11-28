"""Feed-forward neural network demand prediction and evaluation."""
from pathlib import Path
import json, logging
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
logger=logging.getLogger(__name__)
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent

def main():
    logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    df=pd.read_csv(ROOT/"data/processed/traffic_features.csv",parse_dates=["date_time"])
    dt=df.date_time
    df["dow"]=dt.dt.dayofweek; df["hour_sin"]=np.sin(2*np.pi*dt.dt.hour/24); df["hour_cos"]=np.cos(2*np.pi*dt.dt.hour/24)
    df["dow_sin"]=np.sin(2*np.pi*df.dow/7); df["dow_cos"]=np.cos(2*np.pi*df.dow/7)
    numeric=["temp","rain_1h","snow_1h","clouds_all","dow","hour_sin","hour_cos","dow_sin","dow_cos"]
    categorical=["weather_main"]
    X=df[numeric+categorical]; y=df.traffic_volume
    split=int(.8*len(df))
    prep=ColumnTransformer([
      ("num",Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]),numeric),
      ("cat",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))]),categorical)])
    model=Pipeline([("prep",prep),("nn",MLPRegressor(hidden_layer_sizes=(64,32),activation="relu",
      early_stopping=True,max_iter=80,random_state=42,learning_rate_init=.001))])
    model.fit(X.iloc[:split],y.iloc[:split])
    pred=model.predict(X.iloc[split:])
    metrics={"MAE":float(mean_absolute_error(y.iloc[split:],pred)),"R2":float(r2_score(y.iloc[split:],pred))}
    joblib.dump(model,BASE/"models"/"mlp_neural_network_regression.joblib")
    (BASE/"reports"/"deep_learning_metrics.json").write_text(json.dumps(metrics,indent=2))
    logger.info("Neural network holdout metrics: %s",metrics)
if __name__=="__main__": main()
