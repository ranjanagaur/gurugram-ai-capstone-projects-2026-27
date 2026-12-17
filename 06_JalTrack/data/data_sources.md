# Data sources — JalTrack

Access date recorded by the build: 2026-11-27.

A groundwater level is not the number of hours water came in a sector's taps.

Wells were kept when the district name contained Gurugram or Gurgaon, or when coordinates fell inside latitude 28.20–28.56 and longitude 76.60–77.16. The level column is the numeric field identified in the CGWB file. Confirm the unit from that file before comparing wells.

Primary file: `data/processed/gurugram_groundwater.csv`
Rows when this note was written: 1017
Date range: 1996-01-05 to 2024-01-01
data_origin values: cgwb_nwdp

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.