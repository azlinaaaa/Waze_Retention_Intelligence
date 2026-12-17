"""Run from project root: python -m src.pipeline [--input path] [--quick]."""
import argparse,json,logging,hashlib,datetime,platform,importlib.metadata as md
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from scipy.stats import norm
from src.quality import ingest,clean
from src.analysis import analyse
from src.model import fit
from src.segments import segment
from src.warehouse import build_warehouse
ROOT=Path(__file__).resolve().parents[1]
def main(path,root=ROOT,quick=False):
    root=Path(root); cfg=json.loads((root/'config.json').read_text()); out=root/'data/processed'; out.mkdir(parents=True,exist_ok=True)
    (root/'logs').mkdir(exist_ok=True);(root/'models').mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s',handlers=[logging.FileHandler(root/'logs/run.log',mode='a'),logging.StreamHandler()],force=True)
    log=logging.getLogger('retention'); log.info('Starting pipeline; source %s quick=%s',Path(path).name,quick)
    raw,sha=ingest(path); d,audit,issues,dups=clean(raw,cfg); log.info('Quality: %s rows, %s distinct review rows',len(d),(~d.eligible).sum())
    kp,t=analyse(d,cfg); log.info('Completed descriptive and statistical analysis')
    model,ml,mt=fit(d,cfg,quick); log.info('Model winner %s; held-out AP %.4f',ml['winner'],ml['test']['average_precision'])
    d,cl,ct=segment(d,cfg); log.info('Segmentation complete')
    d=d.merge(mt['splits'],on='ID',validate='one_to_one'); t.update(mt);t.update(ct);t.update({'fact_users':d,'quality_rules':audit,'quality_issues':issues,'review_records':d[~d.eligible].copy()})
    # Sample-size planning: normal approximation for equal-arm two-proportion comparison.
    c=cfg['campaign']; p0=c['experiment_baseline_retention']; p1=p0+c['minimum_detectable_lift'];pbar=(p0+p1)/2
    n=int(np.ceil(((norm.ppf(.975)*np.sqrt(2*pbar*(1-pbar))+norm.ppf(.8)*np.sqrt(p0*(1-p0)+p1*(1-p1)))**2)/(p1-p0)**2))
    scenario=[]
    for name in ['downside','base','upside']:
        uplift=c[name+'_uplift']; benefit=c['contacts']*uplift*c['value_per_incremental_retention']; cost=c['contacts']*c['cost_per_contact'];scenario.append({'scenario':name.title(),'contacts':c['contacts'],'incremental_uplift':uplift,'retained':c['contacts']*uplift,'value':benefit,'cost':cost,'net_benefit':benefit-cost})
    t['campaign_scenarios']=pd.DataFrame(scenario)
    for name,df in t.items(): df.to_csv(out/f'{name}.csv',index=False)
    summary={'source':{'file':Path(path).name,'sha256':sha,'description':cfg['source'],'date_coverage':'Single snapshot; observation dates unavailable','raw_rows':len(raw),'duplicates_removed':dups},'kpis':kp,'machine_learning':ml,'segments':cl,'experiment':{'baseline_assumed':p0,'mde':p1-p0,'alpha':.05,'power':.8,'n_per_arm':n,'n_with_10pct_loss_per_arm':int(np.ceil(n/.9))},'config':cfg,'run':{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),'packages':{p:md.version(p) for p in ['numpy','pandas','scipy','scikit-learn','joblib','matplotlib']},'quick':quick}}
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    artifact={'model':model,'threshold':ml['threshold'],'features':ml['selected_features'],'source_sha256':sha,'sklearn':md.version('scikit-learn'),'scope':'eligible synthetic snapshot only'}
    joblib.dump(artifact,root/'models/churn.joblib')
    build_warehouse(root,d,t,summary)
    manifest=[{'file':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(out.glob('*')) if p.name!='manifest.json']
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2));log.info('Complete: %d output tables',len(t));return summary
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=ROOT/'data/raw/waze_dataset.csv');p.add_argument('--quick',action='store_true');a=p.parse_args(); main(a.input,quick=a.quick)
