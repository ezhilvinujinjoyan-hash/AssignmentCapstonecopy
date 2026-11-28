# Part 2 – Python Pipeline Methodology and Findings

## Pipeline design
The pipeline reads the supplied CSV, validates the expected nine-column schema before transformations, parses timestamps, standardises categorical text, converts blank holiday values to the explicit category `None`, removes exact duplicates, validates numeric ranges and writes a sorted cleaned CSV. It uses specific exception handling and logs each cleaning action separately.

## Data quality actions observed in this run
- Raw input: 48,204 rows × 9 columns.
- Exact duplicate rows removed: 17.
- Invalid zero-Kelvin temperature values imputed: 10, using month-specific medians.
- Rainfall sensor spikes above 9,000 mm/hour replaced with month-specific medians: 1.
- Upper-tail rainfall and snow readings capped at the 99.9th percentile: 48 rainfall and 49 snow observations.
- Clean output: 48,187 rows × 9 columns.
- 48,143 blank holiday values were converted to `None`, meaning ordinary days, not treated as unknown or dropped.

## Feature engineering
The feature module adds hour, day of week, day name, month, year, weekend and holiday flags; sine/cosine cyclical encodings for hour and weekday; Celsius temperature; rain/snow indicators; low-visibility indicator; min-max scaled continuous variables; and the fixed Part 2 traffic category (<4,500 Low; 4,500–5,500 Medium; >5,500 High). A separate quartile-based congestion category is created for Part 3.

## Visualisation outputs
Four Matplotlib figures are saved under `figures/`: average traffic by hour, weekday versus weekend, average traffic by weather, and temperature versus traffic. Each figure is saved with an INFO log entry. The plots are descriptive; the temperature plot should be read alongside the weak correlation found in Part 1.

## Mini-application
The CLI supports four commands: `date YYYY-MM-DD`, `peak`, `weekend` and `recommend`. It logs invoked commands and arguments, validates date input, and provides concise user-facing results. Example:
```bash
python part2_python/cli_app/traffic_cli.py --data data/processed/traffic_features.csv peak
```

## Reproducibility
Run the pipeline and feature engineering steps from the repository root using the commands in the root README. The log file is `part2_python/logs/pipeline.log`; the CLI log is `part2_python/logs/cli.log`. Logs include timestamps, severity, module and message. The generated figures and processed datasets are outputs of the scripts, not manually edited data.

## Limitations
The outlier thresholds are documented and deliberately conservative. Monthly median imputation preserves seasonal context but may reduce variation for invalid sensor records. Capping extreme but plausible rainfall/snow tails retains rows but can reduce the influence of rare weather events. The dataset represents only one corridor and does not include incidents or live traffic.
