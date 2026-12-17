"""Score an eligible compatible educational snapshot. No prospective prediction claim."""
import argparse,json
import joblib
import pandas as pd
from src.quality import clean
from src.model import features
from src.pipeline import ROOT
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--input',required=True);a.add_argument('--output',required=True);arg=a.parse_args()
    raw=pd.read_csv(arg.input)
    if 'label' not in raw:raw['label']=pd.NA
    d,_,_,_=clean(raw,json.loads((ROOT/'config.json').read_text()));m=joblib.load(ROOT/'models/churn.joblib')
    d['score']=float('nan');d.loc[d.eligible,'score']=m['model'].predict_proba(features(d[d.eligible]))[:,1]
    d['flag']=pd.NA;d.loc[d.eligible,'flag']=(d.loc[d.eligible,'score']>=m['threshold']).astype(int)
    d[['ID','quality_status','score','flag']].sort_values(['score','ID'],ascending=[False,True]).to_csv(arg.output,index=False)
