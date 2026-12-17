# Data sources — ParkPulse

Access date recorded by the build: 2026-11-27.

Park points are polygon centres. Area, visitor counts and facility condition were not in this extract. Visits are entered after a real count.

Rows are leisure=park or leisure=garden polygons from the green-space extract. A garden inside a campus may be included because the map says so. Check the name before calling it a public park.

Primary file: `data/processed/parks.csv`
Rows when this note was written: 618
Date range: n/a to n/a
data_origin values: openstreetmap

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.