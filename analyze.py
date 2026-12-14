"""Refresh validated analytics tables, executive brief and offline dashboard."""
import csv, json, sqlite3, math
from pathlib import Path
from generate import build
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'
def query(db, name):
    return [dict(r) for r in db.execute((ROOT/'sql'/name).read_text())]
def summary(rows, period, channel='All'):
    selected=[r for r in rows if r['period']==period and (channel=='All' or r['channel']==channel)]
    s=sum(r['sessions'] for r in selected); o=sum(r['orders'] for r in selected); rev=sum(r['revenue_pence'] for r in selected)
    return dict(sessions=s,orders=o,revenue=rev/100,conversion=o/s,aov=rev/100/o)
def decomposition(p,c):
    # Sequential substitution; allocation depends on order; sums exactly.
    return [(c['sessions']-p['sessions'])*p['conversion']*p['aov'], c['sessions']*(c['conversion']-p['conversion'])*p['aov'],c['sessions']*c['conversion']*(c['aov']-p['aov'])]
def analyze(path):
    with sqlite3.connect(path) as db:
        db.row_factory=sqlite3.Row
        quality=query(db,'05_quality.sql')
        if not all(r['passed'] for r in quality): raise ValueError('Quality checks failed; reporting stopped.')
        sales=query(db,'01_sales.sql'); stock=query(db,'02_stockouts.sql'); cohorts=query(db,'03_cohorts.sql'); segments=query(db,'04_segments.sql')
        counts=dict(db.execute('SELECT COUNT(*) AS sessions,COUNT(order_id) AS orders,COUNT(DISTINCT customer_id) AS identified_customers FROM session_fact').fetchone())
        counts['identified_order_pct']=db.execute('SELECT 100.0*COUNT(customer_id)/COUNT(*) FROM session_fact WHERE order_id IS NOT NULL').fetchone()[0]
        trend=[dict(r) for r in db.execute("SELECT day,SUM(revenue_pence)/100.0 AS revenue,COUNT(*) AS sessions,COUNT(order_id) AS orders FROM session_fact WHERE day BETWEEN '2026-11-23' AND '2026-12-06' GROUP BY day ORDER BY day")]
        # In-stock only diagnostic: channel conversion, comparing same calendar weeks.
        in_stock=[dict(r) for r in db.execute("SELECT CASE WHEN day>='2026-11-30' THEN 'Current' ELSE 'Previous' END period,channel,COUNT(*) sessions,COUNT(order_id) orders,1.0*COUNT(order_id)/COUNT(*) conversion FROM session_fact WHERE day BETWEEN '2026-11-23' AND '2026-12-06' AND in_stock=1 GROUP BY period,channel")]
    views={}
    for channel in ('All','App','Web'):
        p=summary(sales,'Previous',channel); c=summary(sales,'Current',channel); d=decomposition(p,c)
        assert math.isclose(sum(d),c['revenue']-p['revenue'],abs_tol=1e-8)
        views[channel]={'previous':p,'current':c,'drivers':d}
    exposed=sum(x['exposed_sessions'] for x in stock); matched=sum(x['matched_sessions'] for x in stock); gap=sum(x['gap_pence'] or 0 for x in stock)/100; expected=sum(x['expected_pence'] or 0 for x in stock)/100; observed=sum(x['observed_pence'] for x in stock)/100
    data={'views':views,'sales':sales,'stock':stock,'cohorts':cohorts,'segments':segments,'quality':quality,'counts':counts,'trend':trend,'in_stock':in_stock,'stock_summary':dict(exposed=exposed,matched=matched,gap=gap,expected=expected,observed=observed)}
    return data

def main():
    OUT.mkdir(exist_ok=True); dbpath=OUT/'retail.sqlite'
    if not dbpath.exists(): build(dbpath)
    d=analyze(dbpath)
    for name in ('sales','stock','cohorts','segments','quality','in_stock','trend'):
        rows=d[name]
        with (OUT/f'{name}.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'results.json').write_text(json.dumps(d,indent=2))
    dashboard=(ROOT/'dashboard_template.html').read_text().replace('__DATA__',json.dumps(d,separators=(',',':')))
    (OUT/'dashboard.html').write_text(dashboard)
    p=d['views']['All']['previous'];c=d['views']['All']['current']; s=d['stock_summary']; app=d['views']['App']; m1={r['cohort']:r['retention'] for r in d['cohorts'] if r['month_index']==1}
    (OUT/'executive_brief.md').write_text(f'''# Online trading | Executive brief
**Synthetic demonstration · Week 30 Nov–6 Dec 2026 vs 23–29 Nov**

## Decision requested
Prioritise an app conversion investigation and restore availability of the two highest-impact products; commission a repeat-purchase diagnostic.

## Findings
- Gross online revenue fell from £{p['revenue']:,.0f} to £{c['revenue']:,.0f} ({(c['revenue']/p['revenue']-1)*100:.1f}%); sessions {p['sessions']:,} → {c['sessions']:,}; conversion {p['conversion']:.2%} → {c['conversion']:.2%}; AOV £{p['aov']:.2f} → £{c['aov']:.2f}.
- Sequential revenue bridge: traffic £{d['views']['All']['drivers'][0]:,.0f}, conversion £{d['views']['All']['drivers'][1]:,.0f}, AOV £{d['views']['All']['drivers'][2]:,.0f}. Effects depend on allocation order and are not causal.
- App revenue fell £{app['previous']['revenue']-app['current']['revenue']:,.0f}; app conversion {app['previous']['conversion']:.2%} → {app['current']['conversion']:.2%}. Check in-stock conversion and breakdown by acquisition source before suggesting a checkout fault. The model contains no checkout-step/error events.
- Stock-out model: {s['matched']:,}/{s['exposed']:,} exposed sessions matched historical in-stock comparisons. Expected gross revenue £{s['expected']:,.0f}, observed substitute revenue £{s['observed']:,.0f}, estimated net gap £{s['gap']:,.0f}. Wool jumper and cotton bedding are leading priorities. This is an estimate, not proven incremental sales loss. Do not add it to the revenue bridge.
- First-observed purchase cohorts: October M1 retention {m1['2026-10']:.1%} vs September {m1['2026-09']:.1%}. Investigate acquisition mix and first-purchase experience; the simulation's growing customer pool itself affects repeat rates.

## Recommendations and measurement
| Action | Proposed owner | Measure |
|---|---|---|
| Investigate app conversion by release, device, traffic source and in-stock product | Online product analytics | Conversion on comparable in-stock sessions; error and checkout-step rates when available |
| Restore availability of leading SKUs; test substitutes | Trading / merchandising | Availability, recovered revenue per exposed session, margin and substitution |
| Investigate first-to-second purchase; design a randomised holdout test | CRM / customer analytics | M1 repeat rate and incremental gross margin per eligible customer |

## Trust and limitations
{d['counts']['sessions']:,} sessions, {d['counts']['orders']:,} orders; {d['counts']['identified_order_pct']:.1f}% of orders linked to fictional customer IDs. Six automated data quality checks pass. Single focal product per session and single order line per order; gross sales exclude returns, discounts, delivery and margin. Anonymous orders are excluded from customer cohorts. December is incomplete and excluded from cohorts. Historical comparison can be confounded by seasonality, app changes and shifting customer mix. No causal claims, real M&S data or proprietary metrics.
''')
    print('Published dashboard, 7 CSVs, results JSON and executive brief; all six quality checks passed.')
if __name__=='__main__':main()
