# Part 1 – Data Analytics Insights Report

## Executive summary and data quality
The supplied dataset contains **48,204 hourly observations and 9 columns**, covering westbound I-94 near Minneapolis–St Paul from 2 October 2012 to 30 September 2018. It has 48,143 blank `holiday` values (ordinary non-holiday observations), 17 exact duplicate rows, 10 zero-Kelvin temperature readings and one rainfall sensor spike above 9,000 mm/hour. `date_time` is initially text and must be parsed; temperature is in Kelvin. The Part 2 pipeline handles these issues and preserves valid observations.

## 1. SQL – annual traffic trends
| Year | Records | Sum of hourly traffic counts | Mean vehicles/hour | YoY change in sum |
|---:|---:|---:|---:|---:|
| 2012 | 2,559 | 8,208,767 | 3,207.8 | — |
| 2013 | 8,573 | 28,177,412 | 3,286.8 | +243.3% |
| 2014 | 4,839 | 15,731,289 | 3,250.9 | −44.2% |
| 2015 | 4,373 | 14,181,206 | 3,242.9 | −9.9% |
| 2016 | 9,306 | 29,494,821 | 3,169.4 | +108.0% |
| 2017 | 10,605 | 35,428,156 | 3,340.7 | +20.1% |

The annual sums vary substantially, but record counts are unequal and 2012 is partial-year. Therefore, the mean hourly volume is more comparable: it fell to 3,169.4 in 2016 and rose to 3,340.7 in 2017, the highest mean in the requested period. Annual totals should not be interpreted as complete-year traffic totals. SQL statements and the SQLite database are included.

## 2. Temperature around holidays
The dataset spells New Year's Day as `New Years Day`. In the requested 2015–2017 window, Labor Day has 1, 2 and 1 records respectively: mean temperatures 295.02 K, 293.17 K and 295.54 K; mean traffic 973, 1,064 and 1,026 vehicles/hour. New Year's Day has no 2015 record, 2 records in 2016 (265.94 K; 1,513 vehicles/hour) and 1 in 2017 (270.62 K; 798 vehicles/hour). These very small samples do not support robust year-on-year conclusions. Observed holiday traffic is low, but the data cannot show that temperature caused it.

## 3. Descriptive statistics and correlation
- Mean traffic: **3,259.82**; median: **3,380** vehicles/hour.
- Sample standard deviation: **1,986.86**; sample variance: **3,947,615.32**.
- Minimum: **0**; maximum: **7,280**; range: **7,280** vehicles/hour.
- Pearson temperature/traffic correlation: **r = 0.130** (weak positive relationship).

The large standard deviation and range indicate substantial variation between quiet and peak periods. Temperature alone has little linear association with traffic. Correlation does not imply causation: time of day, weekday, season, holidays, weather and incidents may affect traffic independently or confound the relationship.

## 4. Probability and congestion
Congestion is defined as traffic volume **>5,500**; clear weather is `weather_main = Clear`; high temperature is **>292 K**. Across 48,204 observations:
- P(Congestion) = **0.1473 (14.73%)**.
- P(Clear) = **0.2778 (27.78%)**.
- P(Congestion AND Clear) = **0.0366 (3.66%)**.
- P(Clear | Congestion) = **0.2483 (24.83%)**.
- P(High Temperature | Congestion) = **0.2630 (26.30%)**.

P(Congestion) × P(Clear) = **0.0409**, which differs from the joint probability 0.0366; therefore, congestion and clear weather are not independent under these definitions. The odds ratio comparing congestion in Clear versus Clouds is **0.735**. Observed congestion odds are lower in Clear than in Clouds conditions, but this is association, not causation.

## 5. Weather impact and smart-city implications
The highest average traffic is under **Clouds** (3,618.4 vehicles/hour; 15,164 records); the lowest is under **Squall** (2,061.8; only 4 records), a difference of **1,556.7 vehicles/hour**. The Squall mean is unstable because its sample is tiny. Weather groups may also occur at different hours and days, so compare them with time-adjusted models before operational use.

The mobility team should prioritise hour/day patterns, monitor cloudy periods as a potential higher-demand condition, and display sample sizes for rare weather. The Power BI dashboard should provide daily trends for 2015–2017, 2017 hourly patterns, weather averages, temperature scatter, KPI cards and hour/weather/traffic-category slicers. These historical, single-corridor results are not live traffic guidance; live incident, roadwork and network data would be needed for deployment.

## Reproducibility and limitations
Raw-data calculations are in `statistics/part1_results.json`; SQL is in `sql/traffic_analysis.sql`. The dataset has uneven annual coverage, sparse holiday observations and only one corridor. Power BI build steps are in `powerbi/POWER_BI_GUIDE.md`.
