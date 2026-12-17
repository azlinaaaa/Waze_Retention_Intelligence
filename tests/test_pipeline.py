import json,unittest,sqlite3,hashlib
from pathlib import Path
import pandas as pd
from src.quality import clean,ingest
from src.analysis import wilson,summarize
from src.model import features
ROOT=Path(__file__).resolve().parents[1]
class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((ROOT/'config.json').read_text());cls.raw,cls.sha=ingest(ROOT/'data/raw/waze_dataset.csv');cls.d,cls.a,cls.issues,cls.dups=clean(cls.raw,cls.cfg);cls.s=json.loads((ROOT/'data/processed/summary.json').read_text())
    def test_schema(self):self.assertEqual(self.raw.shape,(14999,13))
    def test_source_hash(self):self.assertEqual(self.sha,self.s['source']['sha256'])
    def test_labels(self):self.assertEqual(self.d.churn.count(),14299);self.assertEqual(self.d.churn.sum(),2536)
    def test_unique_ids(self):self.assertTrue(self.d.ID.is_unique);self.assertEqual(self.dups,0)
    def test_conflicting_id_rejected(self):
        r=self.raw.head(2).copy();r.loc[r.index[1],'ID']=r.iloc[0].ID
        with self.assertRaises(ValueError):clean(r,self.cfg)
    def test_unknown_label_rejected(self):
        r=self.raw.head(2).copy();r.loc[r.index[0],'label']='invalid'
        with self.assertRaises(ValueError):clean(r,self.cfg)
    def test_quality_policy(self):self.assertEqual(int((~self.d.eligible).sum()),1034);self.assertEqual(self.issues.ID.nunique(),1034)
    def test_audit_counts(self):self.assertEqual(self.a.set_index('rule').affected_records['drives_without_driving_days'],1017)
    def test_no_id_or_label_features(self):self.assertNotIn('ID',features(self.d));self.assertNotIn('label',features(self.d));self.assertNotIn('inactive_days_proxy',features(self.d))
    def test_no_infinite_ratios(self):self.assertFalse(features(self.d).select_dtypes('number').isin([float('inf'),-float('inf')]).any().any())
    def test_wilson(self):
        lo,hi=wilson(2536,14299);self.assertLess(lo,2536/14299);self.assertGreater(hi,2536/14299);self.assertEqual(wilson(0,0),(None,None))
    def test_denominators(self):self.assertEqual(int(summarize(self.d,'engagement').known.sum()),14299)
    def test_scores_holdout_only(self):
        p=pd.read_csv(ROOT/'data/processed/scores.csv');self.assertTrue(set(p.split)=={'test','unlabelled'});self.assertTrue(p.ID.is_unique);self.assertTrue(p.score.between(0,1).all());self.assertTrue(p[p.split=='unlabelled'].churn.isna().all())
    def test_partition(self):
        p=pd.read_csv(ROOT/'data/processed/splits.csv');self.assertEqual(len(p),14999);self.assertTrue(p.ID.is_unique);self.assertEqual((p.split=='review').sum(),1034);self.assertEqual((p.split=='test').sum(),self.s['machine_learning']['test_n'])
    def test_capacity(self):self.assertLessEqual(self.s['machine_learning']['validation_contact_rate'],self.cfg['contact_capacity'])
    def test_confusion(self):
        m=self.s['machine_learning']['test'];self.assertEqual(sum(m[k] for k in ['tp','tn','fp','fn']),m['n']);self.assertEqual(m['tp']+m['fn'],m['positive'])
    def test_db_integrity(self):
        with sqlite3.connect(ROOT/'data/waze.db') as c:
            self.assertEqual(c.execute('pragma integrity_check').fetchone()[0],'ok');self.assertEqual(c.execute('pragma foreign_key_check').fetchall(),[]);self.assertEqual(c.execute('select users,known,churned from v_kpis').fetchone(),(14999,14299,2536))
    def test_sql_outputs(self):
        with sqlite3.connect(ROOT/'data/waze.db') as c:
            for p in (ROOT/'sql').glob('q*.sql'):
                actual=pd.read_sql_query(p.read_text(),c);stored=pd.read_csv(ROOT/'sql/results'/f'{p.stem}.csv');self.assertEqual(len(actual),len(stored),p.name)
    def test_manifest(self):
        for a in json.loads((ROOT/'data/processed/manifest.json').read_text()):self.assertEqual(hashlib.sha256((ROOT/a['file']).read_bytes()).hexdigest(),a['sha256'],a['file'])
if __name__=='__main__':unittest.main()
