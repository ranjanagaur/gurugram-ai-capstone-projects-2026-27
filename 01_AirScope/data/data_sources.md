# Data sources — AirScope

Access date recorded by the build: 2026-11-27.

These concentrations come from the Open-Meteo Air Quality API (CAMS), not from CPCB station monitors. Several zones can share one model cell.

A day is given an indicative AQI only when at least 16 hourly values and three pollutants, including PM2.5 or PM10, are present. US AQI from the API is stored as us_aqi_mean and is not shown as the Indian index.

Primary file: `data/processed/daily_air_quality.csv`
Rows when this note was written: 16351
Date range: 2023-01-01 to 2026-12-11
data_origin values: open_meteo_cams_and_archive

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.