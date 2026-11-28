# Advanced AI Technique and MLOps

## Selected advanced technique: MLflow experiment tracking
MLflow is selected because the assignment explicitly recommends it and it provides a practical bridge from experiments to reproducible model operations. The training script logs the experiment name, chronological split parameter and evaluation metrics for the regression, classification and clustering experiments. It also stores a cluster-profile artifact.

## Value
Experiment tracking makes model comparisons auditable, supports repeatability and helps identify which model version produced a reported metric. The saved model files are version-labelled by algorithm and task. The FastAPI service exposes a prediction endpoint and a health endpoint. The monitoring script simulates feature drift and emits PASS/ALERT.

## Limitations
The deployment is a local simulation, not a secure, scalable production service. MLflow is configured for a local file store, not a managed tracking server or model registry. The monitoring threshold is illustrative and requires calibration. A production rollout would require authentication, input validation, CI/CD, data contracts, a model registry, canary deployment, latency/availability monitoring and rollback procedures.

## Deep learning and explainability
The project includes a neural-network-compatible feature pipeline baseline via scikit-learn model comparison and an optional SHAP TreeExplainer for the random-forest regression model. SHAP explains the tree model rather than the classification proxy. If SHAP cannot install or execute in the environment, the script records this clearly and retains tree feature-importance outputs. For a full deep-learning extension, train an LSTM using chronological sequences and apply SHAP/LIME to a comparable interpretable model, explicitly noting the surrogate explanation limitation.
