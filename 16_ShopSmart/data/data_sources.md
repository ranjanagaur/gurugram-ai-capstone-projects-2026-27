# Data sources — ShopSmart

Access date recorded by the build: 2026-11-27.

UCI Online Retail is a UK gift retailer from 2010–2011. It is not a shop in Gurugram. Stock alerts need a local inventory column.

Negative quantities in the source were treated as returns and removed before weekly totals. That choice changes the total and is documented.

Primary file: `data/processed/reference_weekly_sales.csv`
Rows when this note was written: 53
Date range: 2010-11-29 to 2011-12-05
data_origin values: uci_online_retail

Raw downloads, where the build retained them, are in data/raw.
The collection template in data/sample is a column guide. It is not a set of observations.

Transformations that apply to this project are described in the quality note above.
If a download failed, the failure is in tools/research_log.json and the page stays empty rather than being filled.