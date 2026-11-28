"""Minimal FastAPI prediction service for traffic-volume estimation."""
from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).resolve().parents[1]/"models"/"randomforest_regression.joblib"
app = FastAPI(title="Smart City Traffic Prediction API", version="1.0.0")
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None

class TrafficRequest(BaseModel):
    temp: float = Field(ge=150, le=330)
    rain_1h: float = Field(ge=0, le=9000)
    snow_1h: float = Field(ge=0, le=10)
    clouds_all: int = Field(ge=0, le=100)
    hour: int = Field(ge=0, le=23)
    dow: int = Field(ge=0, le=6)
    month: int = Field(ge=1, le=12)
    is_weekend: int = Field(ge=0, le=1)
    is_holiday: int = Field(ge=0, le=1)
    weather_main: str = "Clouds"

@app.get("/health")
def health():
    return {"status":"PASS" if model else "MODEL_NOT_TRAINED"}

@app.post("/predict")
def predict(payload: TrafficRequest):
    if model is None:
        raise HTTPException(status_code=503,detail="Model not trained. Run train_models.py first.")
    d=payload.model_dump()
    hour=d["hour"]; dow=d["dow"]
    d.update({"hour_sin":__import__("math").sin(2*__import__("math").pi*hour/24),
              "hour_cos":__import__("math").cos(2*__import__("math").pi*hour/24),
              "dow_sin":__import__("math").sin(2*__import__("math").pi*dow/7),
              "dow_cos":__import__("math").cos(2*__import__("math").pi*dow/7),
              "is_low_visibility":int(d["weather_main"] in ["Fog","Mist","Haze","Smoke","Squall"])})
    frame=pd.DataFrame([d])
    features=["temp","rain_1h","snow_1h","clouds_all","hour","dow","month","is_weekend","is_holiday",
              "hour_sin","hour_cos","dow_sin","dow_cos","is_low_visibility","weather_main"]
    return {"predicted_traffic_volume":float(model.predict(frame[features])[0]),"model_version":"rf-regression-v1"}
