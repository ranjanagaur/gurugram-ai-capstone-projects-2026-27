# Data sources — TransitWise

Access date recorded by the build: 2026-11-27.

Scheduled trips are not passenger counts. The GTFS file is an unofficial reconstruction from Chalo's public scheduler, packaged by reclaim.city. It is not an official GMCBL open-data release.

Trip totals count distinct trip_id values in stop_times joined to trips. Times between stops in the source feed are interpolated. Do not treat them as surveyed running times.

Primary file: `data/processed/stops.csv`
Rows when this note was written: 1117
Date range: n/a to n/a
data_origin values: gmcbl_gtfs_reclaim_city

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.