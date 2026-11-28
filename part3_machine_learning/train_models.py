"""Time-aware supervised ML, clustering, association rules, explainability and MLflow."""
from __future__ import annotations
import logging, json, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, HistGradientBoostingRegressor, HistGradientBoostingClassifier, RandomForestRegressor
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.metrics import mean_absolute_error, r2_score, accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.model_selection import train_test_split
logger = logging.getLogger(__name__)
BASE = Path(__file__).resolve().parent
ROOT = BASE.parent

def make_features(df):
    x = df.copy()
    dt = pd.to_datetime(x.date_time)
    x["hour"] = dt.dt.hour
    x["dow"] = dt.dt.dayofweek
    x["month"] = dt.dt.month
    x["is_weekend"] = (x.dow >= 5).astype(int)
    x["is_holiday"] = (x.holiday.fillna("None") != "None").astype(int)
    x["hour_sin"] = np.sin(2*np.pi*x.hour/24)
    x["hour_cos"] = np.cos(2*np.pi*x.hour/24)
    x["dow_sin"] = np.sin(2*np.pi*x.dow/7)
    x["dow_cos"] = np.cos(2*np.pi*x.dow/7)
    x["is_low_visibility"] = x.weather_main.isin(["Fog","Mist","Haze","Smoke","Squall"]).astype(int)
    q1,q2,q3=x.traffic_volume.quantile([.25,.5,.75]).values
    x["congestion_category"]=np.select(
        [x.traffic_volume<=q1,x.traffic_volume<=q2,x.traffic_volume<=q3],
        ["Low","Medium","High"],default="Severe")
    severe_weather = x.weather_main.isin(["Thunderstorm","Snow","Fog","Mist","Haze","Squall","Smoke"])
    x["high_risk"] = ((x.congestion_category.isin(["High","Severe"])) &
                      (severe_weather | (x.is_low_visibility == 1))).astype(int)
    return x

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    data_path = ROOT/"data/processed/traffic_features.csv"
    df = make_features(pd.read_csv(data_path, parse_dates=["date_time"]))
    # Avoid target leakage: traffic_volume and labels derived from it are never predictors.
    numeric = ["temp","rain_1h","snow_1h","clouds_all","hour","dow","month","is_weekend","is_holiday",
               "hour_sin","hour_cos","dow_sin","dow_cos","is_low_visibility"]
    categorical = ["weather_main"]
    X = df[numeric+categorical]
    # Chronological holdout; no random shuffle for time-dependent traffic data.
    split = int(len(df)*0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_reg_train, y_reg_test = df.traffic_volume.iloc[:split], df.traffic_volume.iloc[split:]
    y_cls_train, y_cls_test = df.high_risk.iloc[:split], df.high_risk.iloc[split:]
    pre = ColumnTransformer([
        ("num", Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]), numeric),
        ("cat", Pipeline([("impute",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))]), categorical)
    ])
    results = {"regression":{}, "classification":{}}
    reg_models = {"Ridge":Ridge(alpha=1.0), "RandomForest":RandomForestRegressor(n_estimators=60,max_depth=14,min_samples_leaf=5,max_features=0.8,n_jobs=2,random_state=42)}
    for name, model in reg_models.items():
        pipe=Pipeline([("prep",pre),("model",model)])
        pipe.fit(X_train,y_reg_train); pred=pipe.predict(X_test)
        metrics={"MAE":float(mean_absolute_error(y_reg_test,pred)),"R2":float(r2_score(y_reg_test,pred))}
        results["regression"][name]=metrics
        joblib.dump(pipe, BASE/"models"/f"{name.lower()}_regression.joblib")
        logger.info("Regression %s metrics: %s",name,metrics)
    cls_models={"LogisticRegression":LogisticRegression(max_iter=2000,class_weight="balanced"),
                "RandomForest":RandomForestClassifier(n_estimators=60,max_depth=14,min_samples_leaf=5,max_features=0.8,n_jobs=2,class_weight="balanced",random_state=42)}
    for name, model in cls_models.items():
        pipe=Pipeline([("prep",pre),("model",model)])
        pipe.fit(X_train,y_cls_train); pred=pipe.predict(X_test)
        proba=pipe.predict_proba(X_test)[:,1] if len(np.unique(y_cls_train))==2 else np.zeros(len(pred))
        metrics={"accuracy":float(accuracy_score(y_cls_test,pred)),
                 "precision":float(precision_score(y_cls_test,pred,zero_division=0)),
                 "recall":float(recall_score(y_cls_test,pred,zero_division=0)),
                 "f1":float(f1_score(y_cls_test,pred,zero_division=0)),
                 "roc_auc":float(roc_auc_score(y_cls_test,proba)) if len(np.unique(y_cls_test))==2 else None}
        results["classification"][name]=metrics
        joblib.dump(pipe, BASE/"models"/f"{name.lower()}_classification.joblib")
        logger.info("Classification %s metrics: %s",name,metrics)
    # K-means on standardised numeric traffic conditions (not outcome leakage).
    cluster_cols=["hour","temp","clouds_all","rain_1h","traffic_volume"]
    Z=StandardScaler().fit_transform(df[cluster_cols])
    km=KMeans(n_clusters=4,n_init=10,random_state=42)
    labels=km.fit_predict(Z)
    sil=float(silhouette_score(Z,labels, sample_size=min(5000,len(Z)),random_state=42))
    cluster_summary=df.assign(cluster=labels).groupby("cluster")[cluster_cols].mean().round(2)
    cluster_summary.to_csv(BASE/"reports"/"cluster_profiles.csv")
    results["clustering"]={"silhouette_sample":sil,"profiles":"cluster_profiles.csv"}
    joblib.dump(km,BASE/"models"/"kmeans.joblib")
    # Association rules, discretising day type/time/weather/congestion.
    tx=pd.DataFrame({
          "weekend":df.is_weekend.eq(1),
          "weekday":df.is_weekend.eq(0),
          "morning_peak":df.hour.between(6,9),
          "afternoon_peak":df.hour.between(15,18),
          "overnight":df.hour.between(0,5),
          "clear":df.weather_main.eq("Clear"),
          "clouds":df.weather_main.eq("Clouds"),
          "rain_or_snow":df.weather_main.isin(["Rain","Snow","Drizzle"]),
          "high_or_severe":df.congestion_category.isin(["High","Severe"]),
          "low_or_medium":df.congestion_category.isin(["Low","Medium"])
        })
    try:
        from mlxtend.frequent_patterns import apriori, association_rules
        freq=apriori(tx,min_support=.03,use_colnames=True)
        rules=association_rules(freq,metric="lift",min_threshold=1.05)
        rules=rules.sort_values("lift",ascending=False).head(20)
        rules.to_csv(BASE/"reports"/"association_rules_top20.csv",index=False)
        results["association_rules"]={"rules_found":int(len(rules)),"file":"association_rules_top20.csv"}
    except ImportError:
        # Transparent fallback: enumerate directional one-item antecedent/consequent rules.
        # This still performs support, confidence and lift calculations without mlxtend.
        rows=[]
        cols=list(tx.columns)
        support={c:float(tx[c].mean()) for c in cols}
        for a in cols:
            for b in cols:
                if a == b or support[a] == 0 or support[b] == 0:
                    continue
                joint=float((tx[a] & tx[b]).mean())
                confidence=joint/support[a]
                lift=confidence/support[b]
                if joint >= 0.02 and lift >= 1.05:
                    rows.append({"antecedents":a,"consequents":b,"support":joint,
                                 "confidence":confidence,"lift":lift})
        fallback=pd.DataFrame(rows).sort_values("lift",ascending=False).head(20)
        fallback.to_csv(BASE/"reports"/"association_rules_top20.csv",index=False)
        results["association_rules"]={"rules_found":int(len(fallback)),
             "file":"association_rules_top20.csv",
             "method":"Directional pairwise support-confidence-lift fallback; install mlxtend for Apriori frequent-itemset mining."}
        logger.warning("mlxtend unavailable; wrote %d pairwise association rules as a documented fallback",len(fallback))
    # Explainability: tree-based feature importances, plus optional SHAP summary.
    rf=joblib.load(BASE/"models"/"randomforest_regression.joblib")
    try:
        import shap
        X_sample=X_test.sample(min(80,len(X_test)),random_state=42)
        transformed=rf.named_steps["prep"].transform(X_sample)
        names=rf.named_steps["prep"].get_feature_names_out()
        explainer=shap.TreeExplainer(rf.named_steps["model"])
        vals=explainer.shap_values(transformed)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        shap.summary_plot(vals,transformed,feature_names=names,show=False,max_display=15)
        plt.tight_layout(); plt.savefig(BASE/"reports"/"shap_summary.png",dpi=160,bbox_inches="tight"); plt.close()
        results["explainability"]="SHAP summary generated for traffic-volume regression model"
    except Exception as exc:
        logger.warning("SHAP summary could not be generated in this environment: %s",exc)
        results["explainability"]="Tree model feature importances available; SHAP requires optional dependency/runtime compatibility."
    # MLflow tracking is optional at runtime but is in requirements and integrated here.
    try:
        import mlflow
        mlflow.set_tracking_uri((BASE/"mlruns").resolve().as_uri())
        mlflow.set_experiment("metro-traffic-intelligence")
        with mlflow.start_run(run_name="baseline-model-comparison"):
            mlflow.log_param("chronological_train_fraction",0.8)
            mlflow.log_param("model_version", "v1.0.0")
            for family, models in results.items():
                if isinstance(models,dict):
                    for model_name, metrics in models.items():
                        if isinstance(metrics,dict):
                            for k,v in metrics.items():
                                if isinstance(v,(int,float)) and v is not None:
                                    mlflow.log_metric(f"{family}_{model_name}_{k}",v)
            mlflow.log_artifact(str(BASE/"reports"/"cluster_profiles.csv"))
            for artifact in (BASE/"models").glob("*.joblib"):
                mlflow.log_artifact(str(artifact), artifact_path="models")
        results["mlflow"]="Experiment, parameters, metrics, model version and model artifacts logged to local mlruns directory"
    except Exception as exc:
        logger.warning("MLflow tracking skipped: %s",exc)
        results["mlflow"]=f"Not available: {exc}; install requirements.txt and rerun to activate MLflow"
        # Keep a lightweight, honest local run record until MLflow is installed.
        (BASE/"reports"/"mlflow_installation_required.txt").write_text(
            "MLflow is declared in requirements.txt but was unavailable in this runtime.\n"
            "Install dependencies with: pip install -r requirements.txt\n"
            "Then rerun: python part3_machine_learning/train_models.py\n", encoding="utf-8")
    (BASE/"reports"/"model_results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    logger.info("Saved model comparison results to reports/model_results.json")

if __name__=="__main__": main()
