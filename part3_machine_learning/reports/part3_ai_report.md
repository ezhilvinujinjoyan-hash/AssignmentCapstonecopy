# Part 3 – Machine Learning and AI Report

## 1. Problem framing and data preparation
The supplied data contains hourly traffic, time, holiday and weather information, but no accident records. The assignment therefore requires a proxy accident-risk label. Traffic volume is bucketed into quartiles (Low, Medium, High, Severe); a record is marked proxy high-risk when it falls in High/Severe congestion and coincides with severe or low-visibility weather. This is a constructed operational-condition label, not observed accident occurrence or an actual accident probability.

A shared predictor set uses time variables, weather variables, holiday flag, and cyclical encodings for hour and day of week. Traffic volume and all labels derived from it are excluded from classification predictors to avoid direct leakage. A chronological 80/20 train/test split is used, with the later 20% held out.

## 2. Supervised learning results

### Regression: predict hourly traffic volume
| Algorithm | MAE (vehicles/hour) | R² |
|---|---:|---:|
| Ridge regression baseline | 824.6 | 0.715 |
| Random Forest | 287.0 | 0.930 |

The Random Forest performs better on this chronological holdout, with a mean absolute error of about 287 vehicles/hour. The R² indicates that it explains a high proportion of test-set variation in this retrospective sample. Performance should still be validated on newer periods and other corridors.

### Classification: proxy high-risk conditions
| Algorithm | Accuracy | Precision | Recall | F1 | ROC AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.949 | 0.727 | 0.989 | 0.838 | 0.990 |
| Random Forest | 0.977 | 0.873 | 0.972 | 0.920 | 0.994 |

The Random Forest has the strongest overall scores. These high scores must be interpreted carefully: the model predicts a deterministic proxy label derived from congestion quartiles and weather, not actual crashes. They do not establish real-world accident prediction accuracy.

## 3. Unsupervised learning

### K-means
Four clusters were formed using hour, temperature, cloud cover, rainfall and traffic volume. The sampled silhouette score is **0.307**, suggesting moderate separation rather than perfectly distinct groups.

| Cluster | Mean hour | Mean temp (K) | Mean cloud (%) | Mean rain (mm) | Mean traffic |
|---:|---:|---:|---:|---:|---:|
| 0 | 14.8 | 285.6 | 11.2 | 0.02 | 4214 |
| 1 | 14.5 | 279.5 | 83.3 | 0.09 | 4202 |
| 2 | 3.0 | 278.4 | 43.7 | 0.05 | 825 |
| 3 | 10.7 | 291.3 | 78.2 | 7.43 | 2852 |

Cluster 2 represents overnight low-demand conditions (around 03:00 and fewer than 1,000 vehicles/hour). Clusters 0 and 1 represent daytime higher-volume conditions under differing cloud-cover profiles. Cluster 3 has comparatively wet conditions and moderate traffic. These are descriptive segments; they are not road-state labels that can be assumed to generalise to other locations.

### Association rules
The generated top-20 directional rules use support, confidence and lift. The strongest examples include overnight → Low/Medium traffic (lift 2.00) and afternoon peak → High/Severe traffic (lift 1.91). The overnight rule is intuitive because traffic demand is generally low overnight. The afternoon peak rule supports targeted traffic management during busy commuting hours. These are associations, not causal rules. The repository uses an explicit pairwise support/confidence/lift fallback when `mlxtend` is unavailable; install the requirements to use the full Apriori implementation.

## 4. Deep learning and explainability
A feed-forward neural network (MLPRegressor with two hidden layers) predicts traffic volume. Its chronological holdout metrics are MAE **323.2** vehicles/hour and R² **0.922**. It is competitive with the tree model but slightly less accurate in this run. The Random Forest regression model is also explained using SHAP; see `reports/shap_summary.png`. SHAP values describe how features contribute to the model's traffic-volume predictions; they do not explain causal effects.

## 5. Advanced AI and MLOps
MLflow integration is included in the training script to log experiment parameters, metrics and artifacts. The current execution environment did not have the `mlflow` package installed, so the run explicitly records that MLflow tracking was skipped. Install `requirements.txt` and rerun the training script to generate the MLflow experiment store. Model artifacts are saved with algorithm/task-specific names under `models/`.

A FastAPI service is provided in `deployment/api.py` with `/health` and `/predict` endpoints. Monitoring simulates feature drift by comparing the latest historical 10% window against the full reference data. The simulated run produced overall status **ALERT** because the rainfall mean shifted by more than the configured 25% threshold; temperature, cloud cover and traffic-volume checks passed. This is a demonstration alert, not a live system alert.

## 6. Recommendation system
The recommendation module ranks hours by historical average traffic, filtered by weekday/weekend and optional weather. The CLI run identified 02:00, 03:00 and 01:00 as the quietest average weekday hours. Such recommendations should be contextualised: these hours may be inconvenient or unsafe for some trips, and live incidents, weather and road works are not represented. For practical commuter use, the system should show several low-demand windows and let users balance travel time, convenience and safety.

## 7. Responsible AI, fairness and sustainability
See `reports/responsible_ai.md` and `reports/advanced_ai_and_mlops.md`. The key limitations are single-corridor sampling, absence of accident labels and demographics, proxy-label validity, rare weather categories and potential subgroup error differences. Human oversight, model versioning, audit logs, data quality checks, drift monitoring and rollback are required before any real operational use. Compact models and justified retraining schedules reduce compute cost.

## Conclusion
The project demonstrates an end-to-end prototype combining supervised prediction, clustering, association analysis, a neural network, SHAP, travel-time recommendations, an API mock-up and drift monitoring. It is a historical analytics prototype, not a production traffic-control or accident-prediction system.
