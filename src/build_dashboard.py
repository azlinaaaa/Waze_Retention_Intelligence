"""Build a self-contained offline dashboard from generated data (no CDN/API)."""
import json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def build(root=ROOT):
    root=Path(root);p=root/'data/processed'
    def read(n):return pd.read_csv(p/f'{n}.csv')
    def records(n):return json.loads(read(n).to_json(orient='records'))
    d=read('fact_users')[['ID','device','engagement','quality_status','churn','activity_days','tenure','persona']]
    data={'summary':json.loads((p/'summary.json').read_text()),'users':json.loads(d.to_json(orient='values')),'quality':records('quality_rules'),'missing':records('missingness'),'sensitivity':records('quality_sensitivity'),'pca':records('pca_points'),'comparison':records('comparison'),'importance':records('importance'),'scores':records('scores'),'explanations':records('explanations'),'test_ranks':records('test_ranks')}
    html=(root/'dashboard/template.html').read_text().replace('__DATA__',json.dumps(data,separators=(',',':')).replace('</','<\\/'))
    (root/'dashboard/index.html').write_text(html)
if __name__=='__main__':build()
