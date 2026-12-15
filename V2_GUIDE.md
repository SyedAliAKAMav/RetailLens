# RetailLens V2 — Online customer intelligence

Independent portfolio project with fictional retail data. No M&S data, affiliation, operational deployment or real commercial impact claimed. AI-assisted build; reproduce and understand all analysis before discussing it in an interview.

## Quick start (Windows CMD)

From the extracted `retaillens` folder, run:

```cmd
python generate.py
python analyze.py
python -m unittest discover -s tests -v
python customer_app.py
```

Open http://127.0.0.1:8765 in a local browser. Python 3.10+; no external packages. Stop with Ctrl+C. Use `--port 8766` if the default is occupied. The SQLite database is generated locally, not bundled. The original offline dashboard remains at `output/dashboard.html`.

## New capabilities

Live parameterised SQL through a local Python HTTP server. Date, platform, session source and viewed-category filters update the trading KPIs, equal-length prior comparison, revenue decomposition, trend, stock availability diagnostic and daily CSV export. Separate customer acquisition filter drives cohort retention and RFM segmentation across observed history. Read-only database connections; startup quality gate. CSV export is Power BI-ready; a native Power BI report is not included. No cloud platform integration is claimed.

## Worked scenario (synthetic)

30 Nov–6 Dec vs 23–29 Nov: £9,143 gross revenue vs £17,214 (-46.9%); 3,780 vs 3,979 sessions; conversion 6.72% vs 9.85%; AOV £36 vs £43.91. Sequential bridge: traffic -£861, conversion -£5,199, AOV -£2,011 (rounded). The largest component is conversion; segment by App/Web and availability before drawing conclusions. This is descriptive decomposition, not causal attribution. For retention, examine complete monthly cohorts and distinguish first observed from actual first-ever purchase. RFM segments are transparent rules, not predictions. Investigate appropriate interventions with experimentation and privacy checks before taking action.

## Verification

14 automated tests passed (8 original and 6 new); six original quality checks passed. HTTP root, trading API, customer API and CSV endpoint responded successfully in local Python HTTP checks. Chromium localhost navigation was blocked by the execution environment. The actual dashboard was separately rendered with real SQL-generated response fixtures, and the App filter and customer acquisition UI were exercised. Live browser end-to-end verification still requires a local smoke test. Screenshots are fixture-fed renders of the actual HTML, not design mockups.

## Interview study

1. Explain `session_fact` grain, why a unique order/session key matters, and how revenue reconciles. 2. Recreate conversion and AOV in SQL. 3. Explain parameter binding and filter scope. 4. Walk through the cohort CTEs, censoring and anonymous orders. 5. Discuss RFM limitations and how a targeted retention experiment could measure incremental impact. 6. Explain what you would change when real data includes multi-line orders, returns and multiple funnel steps. 7. Explain why the revenue bridge is not causal. The original `STUDY_GUIDE.md` provides further exercises.
