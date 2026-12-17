# Data sources — GreenMap AI

Access date recorded by the build: 2026-11-27.

Each point is the centre of an OpenStreetMap polygon. Area was not calculated, and this is not NDVI or a green-cover percentage.

Rows are centre points of mapped ways, not full polygons, so area is blank. The zone is the nearest sampling centre. A park that crosses several sectors is not split.

Primary file: `data/processed/green_spaces.csv`
Rows when this note was written: 955
Date range: n/a to n/a
data_origin values: openstreetmap

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.