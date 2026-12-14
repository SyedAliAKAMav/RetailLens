# RetailLens
**Turn online trading data into decisions.** A reproducible customer and commercial analytics portfolio case study inspired by an online retail analyst vacancy. All data is fictional and independently generated; not affiliated with M&S.

## Run it
Python 3.10+; no third-party packages. From this folder:
```sh
python generate.py
python analyze.py
python -m unittest discover -s tests -v
```
Open `output/dashboard.html` in a browser. Filter the sales view by channel and vary the stock-out demand assumption. `output/executive_brief.md` is the decision memo; CSVs can be imported into Power BI. `generate.py` deliberately replaces only the generated database at its default path. `analyze.py` regenerates reporting outputs and stops on failed quality checks.

## Approach
| Question | Method | Artifact |
|---|---|---|
| Why did sales change? | Complete-week comparison; sequential revenue decomposition | 01_sales.sql, dashboard |
| What might stock-outs cost? | SKU × channel × weekday baseline; subtract observed substitute sales | 02_stockouts.sql |
| Why might customers not return? | First-observed order cohorts and RFM | 03_cohorts.sql, 04_segments.sql |
| Can the business trust the numbers? | Grain checks, reconciliation, referential integrity | 05_quality.sql |

## Data model
`customers` (one per fictional ID), `products` (one per SKU), `availability` (one per SKU/day), `sessions` (one focal SKU per session; customer ID nullable), `orders` (zero or one per session, one purchased SKU and quantity). `session_fact` joins these without duplicating sessions. Prices stored in integer pence. 189 days, 1 June–6 December 2026. Seed 42; purposeful stock-out and conversion scenarios embedded in generator. No real user details, network calls, tokens, or commercial data.

## Design decisions
Gross revenue = units × selling price. Conversion = orders / sessions. AOV = revenue / orders. Compare Monday–Sunday windows; no incomplete-week bias. Stock-out baseline uses previous four weeks of in-stock sessions, matching SKU/channel/weekday with 25+ historical observations. Estimated gap is expected revenue less observed substitute revenue, not causal. Cohorts use first *observed* purchase; anonymous buyers excluded; partial December omitted. RFM is a transparent rule-based segmentation, not predictive CLV. Growing synthetic customer pool and period censoring affect retention. The scenario does not include returns, multi-line orders, delivery, margin, checkout-step events, device or release data. These are realistic extensions, not implemented features.

## Project files
- `schema.sql`, `generate.py` — source schema and reproducible data
- `sql/` — analytical queries
- `analyze.py`, `dashboard_template.html` — refresh and reporting layer
- `output/` — generated CSV tables, dashboard and executive brief (database rebuilt locally)
- `tests/` — reconciliation and model checks
- `STUDY_GUIDE.md` — technical walkthrough and interview exercises

AI-assisted portfolio build: understand, reproduce and adapt the analysis yourself before presenting it. SQL is SQLite dialect; Databricks/Spark SQL migration is a learning exercise, not an implemented integration.
