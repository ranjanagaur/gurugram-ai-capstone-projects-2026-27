# Data sources — RainRoute

Access date recorded by the build: 2026-11-27.

Rainfall is reanalysis from the Open-Meteo historical weather API, not an IMD station extract. Waterlogging incidents are not in this file.

IMD 24-hour bands used as a rule: no rain, very light (0.1–2.4 mm), light (2.5–15.5), moderate (15.6–64.4), heavy (64.5–115.5), very heavy (115.6–204.4), extremely heavy (204.5 mm and above). This rule is not a trained flood model.

Primary file: `data/processed/daily_rainfall.csv`
Rows when this note was written: 17040
Date range: 2023-01-01 to 2026-12-11
data_origin values: open_meteo_historical_weather

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.