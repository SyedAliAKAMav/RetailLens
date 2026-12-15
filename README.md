# RetailLens — Online Customer Intelligence
**Turn online trading data into decisions.** A reproducible customer and commercial analytics portfolio case study inspired by an online retail analyst vacancy. All data is fictional and independently generated; not affiliated with M&S.

## V2 — Live interactive customer analytics

Explore **98,855 fictional online sessions, 8,984 transactions and 3,402 synthetic customer profiles** in a SQL-backed dashboard.

- Filter online trading by date range, App/Web, session marketing source and viewed product category.
- Compare equal-length periods for revenue, conversion, AOV, sessions and repeat purchasing.
- Investigate revenue drivers, availability and marketing-source conversion.
- Explore first-observed purchase cohorts and RFM segments by customer acquisition source.
- Export daily aggregated trading data to CSV for further analysis, including in Power BI.

```sh
python generate.py
python analyze.py
python -m unittest discover -s tests -v
python customer_app.py
```

Open **http://127.0.0.1:8765** in a local browser. The server binds to localhost; no hosting, credentials or extra packages required. The generated database stays local.

[Read the V2 walkthrough, commercial example and verification notes](V2_GUIDE.md). The 14 automated Python/SQL tests passed locally, including six new tests. Full live-browser end-to-end verification remains pending. CSVs are Power BI-ready; no native Power BI report or Databricks deployment is included.

## Original offline dashboard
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
- `customer_app.py`, `customer_dashboard.html` — live SQL-backed customer analytics dashboard
- `sql/06_customer_dashboard.sql`, `07_acquisition_cohorts.sql`, `08_customer_rfm.sql` — V2 filter, retention and RFM queries
- `tests/` — reconciliation and model checks (14 tests)
- `V2_GUIDE.md` — V2 walkthrough, commercial scenario and verification
- `STUDY_GUIDE.md` — technical walkthrough and interview exercises

AI-assisted portfolio build: understand, reproduce and adapt the analysis yourself before presenting it. SQL is SQLite dialect; Databricks/Spark SQL migration is a learning exercise, not an implemented integration.
