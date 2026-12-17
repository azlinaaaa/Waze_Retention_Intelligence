"""Generate three notebooks with actual executed outputs and embedded charts."""
from pathlib import Path
import json,io,contextlib,base64,os,re
ROOT=Path(__file__).resolve().parents[1]
def md(t):return {'cell_type':'markdown','metadata':{},'source':t.splitlines(keepends=True)}
def code(t):return {'cell_type':'code','metadata':{},'source':t.splitlines(keepends=True),'execution_count':None,'outputs':[]}
def figure(name):return code(f"from IPython.display import Image, display\ndisplay(Image(filename=str(ROOT / 'assets/{name}.png')))\n")
def write(name,cells):
    ns={}; count=0
    for c in cells:
        if c['cell_type']!='code':continue
        count+=1;c['execution_count']=count;stream=io.StringIO();s=''.join(c['source'])
        if 'from IPython.display import Image, display' in s:
            name_img=re.search(r"assets/([^']+)",s).group(1)
            c['outputs'].append({'output_type':'display_data','metadata':{},'data':{'image/png':base64.b64encode((ROOT/'assets'/name_img).read_bytes()).decode(),'text/plain':['<PNG chart>']}})
        else:
            with contextlib.redirect_stdout(stream):exec(s,ns)
            if stream.getvalue():c['outputs'].append({'output_type':'stream','name':'stdout','text':stream.getvalue().splitlines(keepends=True)})
    nb={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3'}},'nbformat':4,'nbformat_minor':4}
    (ROOT/'notebooks'/name).write_text(json.dumps(nb,indent=1))
setup="""from pathlib import Path
import pandas as pd
import json
ROOT = Path.cwd()
if not (ROOT / 'data/processed').exists():
    ROOT = ROOT.parent
P = ROOT / 'data/processed'
summary = json.loads((P / 'summary.json').read_text())
def table(name):
    return pd.read_csv(P / f'{name}.csv')
"""
def build():
    os.chdir(ROOT)
    write('01_ingestion_quality_and_sql.ipynb',[
      md('# 01 — Ingestion, data quality and SQL\nThis walkthrough reads the original source and reruns critical reconciliations. The educational single snapshot has no dates.'),
      code(setup),
      code("""import hashlib
raw = pd.read_csv(ROOT / 'data/raw/waze_dataset.csv')
print('Shape:', raw.shape)
print('SHA-256:', hashlib.sha256((ROOT / 'data/raw/waze_dataset.csv').read_bytes()).hexdigest())
print('Missing outcomes:', raw.label.isna().sum())
print('Duplicate IDs:', raw.ID.duplicated().sum())
print(raw.dtypes.to_string())"""),
      code("""import sys
sys.path.insert(0, str(ROOT))
from src.quality import ingest, clean
original, digest = ingest(ROOT / 'data/raw/waze_dataset.csv')
cleaned, rules, issues, duplicates = clean(original, summary['config'])
print(rules[['rule','affected_records']].to_string(index=False))
print('Unique review records:', cleaned.loc[~cleaned.eligible,'ID'].nunique())
print('Eligible:', cleaned.eligible.sum())
assert cleaned.ID.is_unique
assert issues.ID.nunique() == (~cleaned.eligible).sum()"""),
      md('**Policy:** preserve observed label counts; investigate questionable activity records and exclude them from primary modelling. Exceptions overlap, so do not sum the counts as unique users.'),
      code("""import sqlite3
with sqlite3.connect(ROOT / 'data/waze.db') as con:
    print('Integrity:', con.execute('PRAGMA integrity_check').fetchone()[0])
    print('Foreign-key exceptions:', con.execute('PRAGMA foreign_key_check').fetchall())
    print(pd.read_sql_query((ROOT/'sql/q01_kpis.sql').read_text(),con).to_string(index=False))
    print(pd.read_sql_query((ROOT/'sql/q02_engagement.sql').read_text(),con).to_string(index=False))"""),
      figure('quality_sensitivity'),
      md('The eligible-only comparison preserves the engagement relationship. See all eighteen executed queries in sql/ and exported results in sql/results/.')])
    write('02_exploration_statistics_segments.ipynb',[
      md('# 02 — Exploratory analysis, statistical evidence and segmentation\nRelationships are descriptive and exploratory, not causal.'),
      code(setup),
      code("""print('Observed engagement:')
print(table('engagement').to_string(index=False))
print('Sensitivity:')
print(table('quality_sensitivity').to_string(index=False))"""),
      figure('engagement'),figure('activity_distribution'),
      code("""print('Missingness diagnostic:')
print(table('missingness').to_string(index=False))
print('Multiple-testing adjusted results:')
print(table('hypotheses').to_string(index=False))"""),
      code("""print('Exploratory adjusted odds ratios:')
print(table('adjusted_odds').to_string(index=False))"""),
      md('Low activity is associated with higher observed churn, including after covariate adjustment and review exclusions. Odds ratios are not risk ratios. Missingness comparisons do not establish missing at random.'),
      figure('correlation'),
      code("""print('K-means selection:')
print(table('cluster_selection').to_string(index=False))
print('Persona profiles:')
print(table('cluster_profiles').to_string(index=False))"""),
      figure('personas'),figure('clusters'),
      md('Descriptive personas are not definitive identities. Silhouette is modest; use them to form research questions.')])
    write('03_machine_learning_and_decision.ipynb',[
      md('# 03 — Classification evaluation and business decision\nThis notebook inspects the saved full training run and recomputes held-out measures from actual scores. Training code is in src/model.py; run python -m src.pipeline to refit all candidates and features.'),
      code(setup),
      code("""from sklearn.metrics import roc_auc_score, average_precision_score, confusion_matrix, precision_score, recall_score
m = summary['machine_learning']
print(table('comparison')[['model','cv_ap','cv_sd','validation_ap']].to_string(index=False))
print('Selected:', m['winner'], 'Threshold:',m['threshold'])
print('Split sizes:', m['train_n'],m['validation_n'],m['test_n'])"""),
      figure('model_comparison'),
      code("""s = table('scores').query("split == 'test'").copy()
pred = (s.score >= m['threshold']).astype(int)
print('ROC-AUC:',round(roc_auc_score(s.churn,s.score),4))
print('Average precision:',round(average_precision_score(s.churn,s.score),4))
print('Prevalence:',round(s.churn.mean(),4))
print('Recall:',round(recall_score(s.churn,pred),4))
print('Precision:',round(precision_score(s.churn,pred),4))
print('Confusion matrix:',confusion_matrix(s.churn,pred))
assert abs(average_precision_score(s.churn,s.score)-m['test']['average_precision'])<1e-10"""),
      figure('pr'),figure('calibration'),figure('capacity'),
      code("""print(table('capacity_test').to_string(index=False))
print('Ablation:')
print(table('ablation').to_string(index=False))
print('Permutation importance:')
print(table('importance').head(8).to_string(index=False))"""),
      md('Holdout ranking helps identify trade-offs, but substantial errors remain. These scores cannot validate forward-looking decisions; collect temporal data before contacting users.'),
      code("""print('Illustrative campaign scenarios:')
print(table('campaign_scenarios').to_string(index=False))
print('Planning assumptions:',summary['experiment'])"""),
      md('Model ranking does not measure treatment effect. Only a randomized test with a subsequent outcome can estimate incremental retention. See the experiment plan and model card.')])
if __name__=='__main__':build()
