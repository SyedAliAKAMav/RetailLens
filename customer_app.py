"""Local customer analytics dashboard. Standard-library Python, SQLite, parameterised SQL."""
import json, sqlite3, csv, io, argparse
from pathlib import Path
from datetime import date,timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
from generate import build
ROOT=Path(__file__).resolve().parent
DB=ROOT/'output/retail.sqlite'
START='2026-06-01'; END='2026-12-06'
CHANNELS=('All','App','Web'); SOURCES=('All','Organic','Paid','Email','Direct'); CATEGORIES=('All','Beauty','Clothing','Home')
def filters(params):
    a=params.get('start','2026-11-30'); b=params.get('end',END)
    date.fromisoformat(a); date.fromisoformat(b)
    if not START<=a<=b<=END: raise ValueError('Select dates inside the dataset.')
    c=params.get('channel','All'); s=params.get('source','All'); k=params.get('category','All')
    if c not in CHANNELS or s not in SOURCES or k not in CATEGORIES: raise ValueError('Invalid filter.')
    return a,b,c,s,k

def rows(db,q,p=()): return [dict(r) for r in db.execute(q,p)]
def trading(params, path=DB):
    a,b,c,s,k=filters(params); args=(a,b,c,c,s,s,k,k)
    with sqlite3.connect(f'file:{Path(path).resolve().as_posix()}?mode=ro',uri=True) as db:
        db.row_factory=sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        q=(ROOT/'sql/06_customer_dashboard.sql').read_text()
        # The same filtered CTE drives all outputs; orders never duplicate sessions.
        def run(tail,p=args): return rows(db,q+'\n'+tail,p)
        base='SELECT COUNT(*) sessions,COUNT(order_id) orders,COALESCE(SUM(revenue_pence),0) revenue_pence,COUNT(DISTINCT CASE WHEN order_id IS NOT NULL THEN customer_id END) buyers,COUNT(CASE WHEN order_id IS NOT NULL AND customer_id IS NOT NULL THEN 1 END) identified_orders FROM scoped'
        current=run(base)[0]
        days=(date.fromisoformat(b)-date.fromisoformat(a)).days+1
        prior_end=date.fromisoformat(a)-timedelta(days=1); prior_start=prior_end-timedelta(days=days-1)
        prior=run(base,(prior_start.isoformat(),prior_end.isoformat(),*args[2:]))[0] if prior_start.isoformat()>=START else None
        trend=run('SELECT day,COUNT(*) sessions,COUNT(order_id) orders,SUM(revenue_pence) revenue_pence FROM scoped GROUP BY day ORDER BY day')
        channels=run('SELECT channel,COUNT(*) sessions,COUNT(order_id) orders,SUM(revenue_pence) revenue_pence FROM scoped GROUP BY channel ORDER BY channel')
        sources=run('SELECT source,COUNT(*) sessions,COUNT(order_id) orders,SUM(revenue_pence) revenue_pence FROM scoped GROUP BY source ORDER BY sessions DESC')
        cats=run('SELECT category,COUNT(*) sessions,COUNT(order_id) orders,SUM(revenue_pence) revenue_pence FROM scoped GROUP BY category ORDER BY revenue_pence DESC')
        repeat=run('SELECT COUNT(*) buyers,COALESCE(SUM(n>=2),0) repeat_buyers FROM (SELECT customer_id,COUNT(order_id) n FROM scoped WHERE order_id IS NOT NULL AND customer_id IS NOT NULL GROUP BY customer_id)')[0]
        stocks=run('SELECT in_stock,COUNT(*) sessions,COUNT(order_id) orders,SUM(revenue_pence) revenue_pence FROM scoped GROUP BY in_stock')
    def enrich(r):
        if r is None:return None
        r['conversion']=r['orders']/r['sessions'] if r['sessions'] else None;r['aov']=r['revenue_pence']/100/r['orders'] if r['orders'] else None;return r
    current=enrich(current);prior=enrich(prior)
    bridge=None
    if prior and all(x['orders'] for x in (prior,current)):
        p=prior; t=current
        bridge=[(t['sessions']-p['sessions'])*p['conversion']*p['aov'],t['sessions']*(t['conversion']-p['conversion'])*p['aov'],t['sessions']*t['conversion']*(t['aov']-p['aov'])]
    return dict(current=current,prior=prior,prior_dates=[prior_start.isoformat(),prior_end.isoformat()] if prior else None,trend=[enrich(r) for r in trend],channels=[enrich(r) for r in channels],sources=[enrich(r) for r in sources],categories=[enrich(r) for r in cats],repeat=repeat,stocks=[enrich(r) for r in stocks],bridge=bridge,filters=[a,b,c,s,k])

def customer(acq='All',path=DB):
    if acq not in SOURCES:raise ValueError('Invalid acquisition channel.')
    with sqlite3.connect(f'file:{Path(path).resolve().as_posix()}?mode=ro',uri=True) as db:
        db.row_factory=sqlite3.Row
        cohort=rows(db,(ROOT/'sql/07_acquisition_cohorts.sql').read_text(),(acq,acq))
        segments=rows(db,(ROOT/'sql/08_customer_rfm.sql').read_text(),(acq,acq))
        quality=rows(db,(ROOT/'sql/05_quality.sql').read_text())
    return dict(cohorts=cohort,segments=segments,quality=quality,acquisition=acq)
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u=urlparse(self.path); p={k:v[-1] for k,v in parse_qs(u.query).items()}
        try:
            if u.path=='/': return self.send_content((ROOT/'customer_dashboard.html').read_bytes(),'text/html; charset=utf-8')
            if u.path=='/api/trading': return self.send_content(json.dumps(trading(p)).encode(),'application/json')
            if u.path=='/api/customer': return self.send_content(json.dumps(customer(p.get('acquisition','All'))).encode(),'application/json')
            if u.path=='/api/export':
                d=trading(p); f=io.StringIO(); w=csv.DictWriter(f,fieldnames=['day','sessions','orders','revenue_pence','conversion','aov']);w.writeheader();w.writerows(d['trend']);return self.send_content(f.getvalue().encode(),'text/csv','trading-daily.csv')
            self.send_error(404)
        except ValueError as e: self.send_content(json.dumps({'error':str(e)}).encode(),'application/json',status=400)
    def send_content(self,b,t,filename=None,status=200):
        self.send_response(status);self.send_header('Content-Type',t);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store')
        if filename:self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
        self.end_headers();self.wfile.write(b)
if __name__=='__main__':
    if not DB.exists():build(DB)
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);args=parser.parse_args()
    if not all(r['passed'] for r in customer()['quality']):raise SystemExit('Quality checks failed; reporting stopped.')
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    print(f'RetailLens Customer Intelligence: http://127.0.0.1:{args.port}',flush=True)
    server.serve_forever()
