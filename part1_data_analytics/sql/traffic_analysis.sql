-- Smart City Traffic Intelligence: SQLite analysis
-- Run from repository root after loading CSV into SQLite table traffic.
-- Example import: use Python's sqlite3/pandas or SQLite CLI .import.

-- 1. Verify data volume and date coverage
SELECT COUNT(*) AS total_rows,
       MIN(date_time) AS first_timestamp,
       MAX(date_time) AS last_timestamp
FROM traffic;

-- 2. Annual totals and mean hourly traffic, requested years 2012-2017
SELECT CAST(substr(date_time, 1, 4) AS INTEGER) AS year,
       COUNT(*) AS hourly_records,
       SUM(traffic_volume) AS total_vehicles,
       ROUND(AVG(traffic_volume), 2) AS mean_hourly_traffic
FROM traffic
WHERE CAST(substr(date_time, 1, 4) AS INTEGER) BETWEEN 2012 AND 2017
GROUP BY year
ORDER BY year;

-- 3. Year-on-year total change
WITH annual AS (
  SELECT CAST(substr(date_time, 1, 4) AS INTEGER) AS year,
         SUM(traffic_volume) AS total_vehicles
  FROM traffic
  WHERE CAST(substr(date_time, 1, 4) AS INTEGER) BETWEEN 2012 AND 2017
  GROUP BY year
)
SELECT year, total_vehicles,
       LAG(total_vehicles) OVER (ORDER BY year) AS previous_year,
       total_vehicles - LAG(total_vehicles) OVER (ORDER BY year) AS absolute_change,
       ROUND(100.0 * (total_vehicles - LAG(total_vehicles) OVER (ORDER BY year))
         / NULLIF(LAG(total_vehicles) OVER (ORDER BY year), 0), 2) AS pct_change
FROM annual ORDER BY year;

-- 4. New Year's Day and Labor Day temperature / traffic by year.
-- Dataset spelling is "New Years Day" (without apostrophe).
SELECT CAST(substr(date_time, 1, 4) AS INTEGER) AS year,
       holiday, COUNT(*) AS records,
       ROUND(AVG(temp), 2) AS mean_temp_kelvin,
       ROUND(AVG(traffic_volume), 2) AS mean_traffic
FROM traffic
WHERE holiday IN ('New Years Day', 'Labor Day')
  AND CAST(substr(date_time, 1, 4) AS INTEGER) BETWEEN 2015 AND 2017
GROUP BY year, holiday ORDER BY holiday, year;

-- 5. Descriptive statistics (SQLite supports AVG, MIN, MAX; calculate
-- median/stddev/variance in Python or a SQLite extension).
SELECT COUNT(traffic_volume) AS n,
       ROUND(AVG(traffic_volume), 2) AS mean,
       MIN(traffic_volume) AS minimum,
       MAX(traffic_volume) AS maximum,
       MAX(traffic_volume) - MIN(traffic_volume) AS range
FROM traffic;

-- 6. Congestion and clear-weather probabilities.
-- Congestion: traffic_volume > 5500. Clear weather: weather_main = 'Clear'.
WITH flags AS (
 SELECT CASE WHEN traffic_volume > 5500 THEN 1 ELSE 0 END AS congestion,
        CASE WHEN weather_main = 'Clear' THEN 1 ELSE 0 END AS clear_weather
 FROM traffic
)
SELECT COUNT(*) AS n,
       AVG(1.0 * congestion) AS p_congestion,
       AVG(1.0 * clear_weather) AS p_clear,
       AVG(1.0 * congestion * clear_weather) AS p_congestion_and_clear,
       SUM(congestion * clear_weather) * 1.0 / NULLIF(SUM(congestion),0)
          AS p_clear_given_congestion
FROM flags;

-- 7. High temperature conditional probability (>292 K) given congestion.
SELECT AVG(CASE WHEN temp > 292 THEN 1.0 ELSE 0.0 END) AS p_high_temp_given_congestion
FROM traffic WHERE traffic_volume > 5500;

-- 8. Clear vs cloudy congestion odds ratio (Clouds is the comparison group).
WITH cells AS (
 SELECT
  SUM(CASE WHEN weather_main='Clear' AND traffic_volume>5500 THEN 1 ELSE 0 END) AS a,
  SUM(CASE WHEN weather_main='Clear' AND traffic_volume<=5500 THEN 1 ELSE 0 END) AS b,
  SUM(CASE WHEN weather_main='Clouds' AND traffic_volume>5500 THEN 1 ELSE 0 END) AS c,
  SUM(CASE WHEN weather_main='Clouds' AND traffic_volume<=5500 THEN 1 ELSE 0 END) AS d
 FROM traffic
)
SELECT a,b,c,d, (1.0*a*d)/NULLIF(b*c,0) AS clear_vs_cloudy_odds_ratio
FROM cells;
