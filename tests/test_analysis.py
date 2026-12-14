import unittest, tempfile, sqlite3, math, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from generate import build
from analyze import analyze
class AnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(); cls.db=build(Path(cls.temp.name)/'test.sqlite'); cls.d=analyze(cls.db)
    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()
    def test_counts(self): self.assertEqual(self.d['counts']['sessions'],98855); self.assertEqual(self.d['counts']['orders'],8984)
    def test_quality(self): self.assertTrue(all(r['passed'] for r in self.d['quality']))
    def test_revenue_bridge(self):
        for v in self.d['views'].values(): self.assertAlmostEqual(sum(v['drivers']),v['current']['revenue']-v['previous']['revenue'])
    def test_channel_reconciliation(self):
        for p in ('current','previous'):
            for m in ('revenue','orders','sessions'): self.assertAlmostEqual(self.d['views']['All'][p][m],sum(self.d['views'][c][p][m] for c in ('App','Web')))
    def test_stock_gap(self):
        s=self.d['stock_summary']; self.assertLessEqual(s['matched'],s['exposed']); self.assertAlmostEqual(s['gap'],s['expected']-s['observed']); self.assertGreater(s['gap'],0)
    def test_cohorts(self):
        for r in self.d['cohorts']:
            self.assertTrue(0<=r['retention']<=1); self.assertLessEqual(r['month_index'],11-int(r['cohort'][-2:])); self.assertAlmostEqual(r['retention'],r['active']/r['cohort_size'])
            if r['month_index']==0:self.assertEqual(r['active'],r['cohort_size'])
    def test_segments(self):
        with sqlite3.connect(self.db) as c: n,rev=c.execute('SELECT COUNT(DISTINCT customer_id),SUM(revenue_pence) FROM session_fact WHERE order_id IS NOT NULL AND customer_id IS NOT NULL').fetchone()
        self.assertEqual(sum(r['customers'] for r in self.d['segments']),n);self.assertEqual(sum(r['revenue_pence'] for r in self.d['segments']),rev)
    def test_quality_gate(self):
        with sqlite3.connect(self.db) as c:
            c.execute('DROP VIEW session_fact');c.execute('CREATE VIEW session_fact AS SELECT 1 AS session_id,0 AS revenue_pence')
        # Count/revenue quality failures trigger the gate before analytical queries run.
        try:
            with self.assertRaisesRegex(ValueError,'Quality checks failed'): analyze(self.db)
        finally:
            build(self.db)
if __name__=='__main__':unittest.main()
