# Responsible, Fair and Sustainable AI Assessment

## Data coverage and sampling limitations
The supplied dataset records hourly westbound traffic on one I-94 corridor near Minneapolis–St Paul, from October 2012 to September 2018. It is not a city-wide or multi-road sample. It does not include road incidents, driver characteristics, vehicle types, lane closures, special events, or live traffic feeds. Conclusions should not be transferred to other corridors or current conditions without external validation.

## Proxy accident-risk label
No accident dataset was supplied. The classification target is therefore a proxy: high/severe traffic-volume quartiles combined with severe or low-visibility weather. This label identifies potentially challenging traffic conditions, not actual crashes or an individual's accident probability. The label is partly constructed from traffic volume and weather, so classification scores measure agreement with this constructed rule rather than accident prediction. The target must never be presented as a validated safety-risk score.

## Leakage and evaluation
Traffic volume and any categories derived from it are excluded from the classification predictors to avoid direct target leakage. A chronological holdout is used to reduce look-ahead bias. The dataset still contains temporal dependence and repeated seasonal patterns; a single split is not enough to establish operational generalisation. Evaluate performance by season, hour, weekday/weekend and weather group before deployment.

## Fairness and error distribution
There are no demographic or neighbourhood attributes in the dataset, so demographic fairness cannot be measured. However, error rates may differ for rare weather conditions, holidays, overnight hours and extreme traffic periods. Report subgroup MAE/recall and support counts; avoid strong conclusions for very small groups. A high false-negative rate in severe weather could create a misleading sense of safety, while false positives may cause unnecessary warnings.

## Governance and human oversight
Before operational use, require data-quality checks, documented model cards, versioned training data and code, independent validation, security review, access controls, audit logs, drift monitoring, incident response and a named accountable owner. Keep a human traffic-operations officer in the decision loop. Communicate uncertainty and the proxy-label limitation in every user-facing interface. Revalidate after road, sensor, policy or weather-distribution changes.

## Sustainability
Prefer compact tree-based models and scheduled retraining over unnecessarily large deep neural networks. Track training duration, CPU/GPU use, memory and model size. Cache reusable features, avoid repeated full-data processing, and deploy only models whose incremental operational value justifies their compute and maintenance cost. The current project is a research prototype, not a live traffic-control system.
