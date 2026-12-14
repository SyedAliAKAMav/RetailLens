"""Deterministic fictional retailer. No company or personal records."""
import random, sqlite3
from datetime import date,timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parent
START=date(2026,6,1); END=date(2026,12,6); LAST=date(2026,11,30)
PRODUCTS=[(1,'Cotton T-shirt','Clothing',1800),(2,'Straight jeans','Clothing',4200),(3,'Wool jumper','Clothing',4800),(4,'Everyday trainers','Clothing',5500),(5,'Cotton bedding','Home',4500),(6,'Table lamp','Home',3600),(7,'Bath towel set','Home',2400),(8,'Dinnerware set','Home',3800),(9,'Hand cream','Beauty',800),(10,'Body wash','Beauty',1200),(11,'Fragrance','Beauty',3200),(12,'Gift set','Beauty',2500)]
def build(path):
    rng=random.Random(42); path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): path.unlink()
    with sqlite3.connect(path) as db:
        db.executescript((ROOT/'schema.sql').read_text()); db.executemany('INSERT INTO products VALUES(?,?,?,?)',PRODUCTS)
        pool=[]; cid=sid=oid=0; categories={p[0]:p[2] for p in PRODUCTS}; prices={p[0]:p[3] for p in PRODUCTS}
        for i in range((END-START).days+1):
            d=START+timedelta(days=i); day=d.isoformat(); sources=['Organic','Paid','Email','Direct']; daily=[]
            for _ in range(18):
                cid+=1; source=rng.choices(sources,[35,32,13,20])[0]; daily.append(cid); db.execute('INSERT INTO customers VALUES(?,?,?)',(cid,day,source))
            pool+=daily
            avail={p[0]:int(not ((d>=LAST and p[0] in (3,5) and d.weekday()<=4) or rng.random()<0.035)) for p in PRODUCTS}
            db.executemany('INSERT INTO availability VALUES(?,?,?)',[(day,p,a) for p,a in avail.items()])
            n=int((460+0.5*i)*(1.12 if d.weekday()>=5 else 1)*(0.94 if d>=LAST else 1)*rng.uniform(.95,1.05))
            sessions=[]; orders=[]
            for _ in range(n):
                sid+=1; channel=rng.choices(['Web','App'],[58,42])[0]; source=rng.choices(sources,[35,32,13,20])[0]
                customer=None if rng.random()<.23 else rng.choice(daily if rng.random()<.18 else pool)
                product=rng.choices(list(prices),[12,10,15,8,14,7,7,5,6,6,4,6])[0]
                sessions.append((sid,day,customer,channel,source,product))
                prob=(.115 if channel=='App' else .088)*({'Email':1.2,'Paid':.8}.get(source,1))
                # Deliberate simulation patterns, not actual causes in a real retailer.
                if d>=LAST and channel=='App': prob*=.72
                if customer is not None and customer in daily: prob*=.82
                purchased=product
                if not avail[product]:
                    alternatives=[p for p in prices if p!=product and avail[p] and categories[p]==categories[product]]
                    prob*=.28
                    purchased=rng.choice(alternatives) if alternatives else None
                if purchased is not None and rng.random()<prob:
                    oid+=1; qty=rng.choices([1,2,3],[80,17,3])[0]; price=prices[purchased]
                    orders.append((oid,sid,purchased,qty,price))
            db.executemany('INSERT INTO sessions VALUES(?,?,?,?,?,?)',sessions); db.executemany('INSERT INTO orders VALUES(?,?,?,?,?)',orders)
    return path
if __name__=='__main__': print(build(ROOT/'output/retail.sqlite'))
