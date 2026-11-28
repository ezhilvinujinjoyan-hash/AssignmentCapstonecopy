# Power BI Desktop build guide

A `.pbix` file must be created and saved in Power BI Desktop. It cannot be reliably authored in this Python-only workspace. Use `data/processed/traffic_clean.csv` as the source after running the pipeline.

## Power Query
1. Get Data → Text/CSV → select `traffic_clean.csv`.
2. Set `date_time` to Date/Time; numeric columns to Decimal/Whole Number as appropriate.
3. Confirm blank holiday entries are represented as `None` in the cleaned file.
4. Add `Hour = Time.Hour(DateTime.Time([date_time]))`.
5. Add `Temperature_C = [temp] - 273.15`.
6. Add `Traffic Category`: Low when volume < 4500; Medium when volume is >=4500 and <=5500; High when >5500.
7. Apply changes.

## Suggested DAX measures
```DAX
Total Hours Analysed = COUNTROWS('traffic_clean')
Average Traffic = AVERAGE('traffic_clean'[traffic_volume])
Average Temperature C = AVERAGE('traffic_clean'[temp]) - 273.15
```
For the requested daily trend, create a Date column:
```DAX
Date = DATE(YEAR('traffic_clean'[date_time]), MONTH('traffic_clean'[date_time]), DAY('traffic_clean'[date_time]))
```

## Required visuals
- Line chart: Date on X-axis, Average Traffic on Y-axis; filter years to 2015, 2016, 2017.
- Clustered column chart: Hour on X-axis, Average Traffic on Y-axis; page or visual filter year = 2017.
- Bar chart: weather_main on axis, Average Traffic as value; sort descending.
- Scatter: temp_c on X, traffic_volume on Y; optionally weather_main as legend.
- Three KPI cards: Total Hours Analysed, Average Traffic, Average Temperature C.
- Slicers: Hour, weather_main, Traffic Category.

## Design / quality checks
Use descriptive titles, units, consistent formatting, sensible axis scales and readable labels. Test slicer interactions and confirm the daily line chart is filtered to 2015–2017. Save as `traffic_intelligence_dashboard.pbix` in this folder. Do not claim the PBIX is complete until it has been built and checked in Power BI Desktop.
