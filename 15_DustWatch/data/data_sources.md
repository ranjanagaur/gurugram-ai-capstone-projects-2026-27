# Data sources — DustWatch

Access date recorded by the build: 2026-11-27.

DustWatch does not load PM2.5, PM10 or AQI. Construction polygons are context, not a dust reading.

Features are OpenStreetMap ways tagged landuse=construction or with a construction key, stored as centre points. A construction site can be dusty or not. The tag does not say which.

Primary file: `data/processed/construction_sites.csv`
Rows when this note was written: 128
Date range: n/a to n/a
data_origin values: openstreetmap

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.