import unittest,math,sqlite3
from customer_app import trading,customer,DB
class CustomerDashboardTests(unittest.TestCase):
    def test_reconcile(self):
        d=trading({});c=d['current'];p=d['prior'];self.assertEqual(c['sessions'],3780);self.assertEqual(sum(x['orders'] for x in d['channels']),c['orders']);self.assertEqual(sum(x['revenue_pence'] for x in d['categories']),c['revenue_pence']);self.assertAlmostEqual(sum(d['bridge']),(c['revenue_pence']-p['revenue_pence'])/100)
    def test_filters(self):
        d=trading(dict(channel='App',source='Email',category='Home'));self.assertEqual([r['channel'] for r in d['channels']],['App']);self.assertEqual([r['source'] for r in d['sources']],['Email']);self.assertEqual([r['category'] for r in d['categories']],['Home'])
        with sqlite3.connect(DB) as db:
            n=db.execute("SELECT count(*) FROM session_fact WHERE day BETWEEN '2026-11-30' AND '2026-12-06' AND channel='App' AND source='Email' AND category='Home'").fetchone()[0]
        self.assertEqual(d['current']['sessions'],n)
    def test_invalid(self):
        for p in ({'channel':"All' OR 1=1"},{'start':'2026-12-07'},{'end':'2026-06-01'}):
            with self.assertRaises(ValueError):trading(p)
    def test_cohort(self):
        for source in ['All','Organic','Paid','Email','Direct']:
            d=customer(source);self.assertTrue(all(0<=r['retention']<=1 for r in d['cohorts']));self.assertTrue(all(r['retention']==1 for r in d['cohorts'] if r['month_index']==0));self.assertTrue(all(r['passed'] for r in d['quality']))
    def test_no_prior(self):self.assertIsNone(trading({'start':'2026-06-01','end':'2026-06-07'})['prior'])
    def test_acquisition_partition(self):
        all_n=sum(r['customers'] for r in customer()['segments']);parts=sum(r['customers'] for s in ['Organic','Paid','Email','Direct'] for r in customer(s)['segments']);self.assertEqual(all_n,parts)
if __name__=='__main__':unittest.main()
