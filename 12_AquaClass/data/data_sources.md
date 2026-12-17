# Data sources — AquaClass

Access date recorded by the build: 2026-11-27.

There is no downloaded school meter series. Anomaly detection runs only on rows the group enters.

Litres per student should be calculated only when both litres and a real student count are present.

Primary file: `data/collected/observations.csv`
Rows when this note was written: 0
Date range: n/a to n/a
data_origin values: n/a

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.