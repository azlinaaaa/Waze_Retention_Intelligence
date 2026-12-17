"""Immutable ingestion, row-level validation and explicit eligibility."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

NUM = ['sessions','drives','total_sessions','n_days_after_onboarding','total_navigations_fav1','total_navigations_fav2','driven_km_drives','duration_minutes_drives','activity_days','driving_days']
REQUIRED = ['ID','label',*NUM,'device']
RULES = {
    'sessions_without_activity':'Positive monthly sessions but zero active days',
    'drives_without_driving_days':'Positive monthly drives but zero driving days',
    'lifetime_below_monthly':'Estimated lifetime sessions below monthly sessions',
    'driving_exceeds_activity':'Driving days exceed active days',
    'invalid_numeric':'Invalid, missing or out-of-range numeric measurement',
    'unknown_device':'Unexpected or absent device',
}
def ingest(path):
    path=Path(path)
    raw=pd.read_csv(path)
    if set(raw.columns)!=set(REQUIRED): raise ValueError(f'Schema mismatch: {raw.columns.tolist()}')
    return raw[REQUIRED],hashlib.sha256(path.read_bytes()).hexdigest()

def clean(raw,cfg):
    d=raw.copy().drop_duplicates()
    ids=pd.to_numeric(d.ID,errors='coerce')
    if ids.isna().any() or (ids%1!=0).any() or ids.duplicated().any(): raise ValueError('Null, noninteger or conflicting ID')
    d['ID']=ids.astype(int)
    labels=d.label.astype('string').str.strip().str.lower().replace('',pd.NA)
    if not labels.dropna().isin(['churned','retained']).all(): raise ValueError('Unrecognised label')
    d['label']=labels
    d['churn']=labels.map({'churned':1,'retained':0}).astype('Float64')
    d['device']=d.device.astype('string').str.strip().str.lower().map({'android':'Android','iphone':'iPhone'}).fillna('Unknown')
    bad_all=pd.Series(False,index=d.index)
    for col in NUM:
        v=pd.to_numeric(d[col],errors='coerce')
        bad=~np.isfinite(v)|(v<0)
        if col in ['activity_days','driving_days']: bad|=(v>31)|(v%1!=0)
        bad_all |= bad
        d[col]=v.mask(bad)
    flags=pd.DataFrame({
      'sessions_without_activity':(d.sessions>0)&(d.activity_days==0),
      'drives_without_driving_days':(d.drives>0)&(d.driving_days==0),
      'lifetime_below_monthly':d.total_sessions<d.sessions,
      'driving_exceeds_activity':d.driving_days>d.activity_days,
      'invalid_numeric':bad_all,
      'unknown_device':d.device.eq('Unknown')
    },index=d.index).fillna(False).astype(bool)
    d['quality_flag_count']=flags.sum(axis=1)
    d['eligible']=d.quality_flag_count.eq(0)
    d['quality_status']=np.where(d.eligible,'Eligible','Review')
    a,b=cfg['low_activity_max'],cfg['medium_activity_max']
    d['engagement']=pd.cut(d.activity_days,[-1,a,b,31],labels=['Low','Medium','High']).astype('string').fillna('Unknown')
    d['tenure']=pd.cut(d.n_days_after_onboarding,[-1,90,365,np.inf],labels=['0-90 days','91-365 days','366+ days']).astype('string').fillna('Unknown')
    issue_log=flags.assign(ID=d.ID).melt(id_vars='ID',var_name='rule',value_name='flag')
    issue_log=issue_log[issue_log.flag].drop(columns='flag')
    issue_log['description']=issue_log.rule.map(RULES)
    audit=pd.DataFrame({'rule':list(RULES),'description':list(RULES.values()),'affected_records':[int(flags[k].sum()) for k in RULES]})
    audit['policy']='Review; preserve observed label counts; exclude from primary model and clusters'
    return d.reset_index(drop=True),audit,issue_log.reset_index(drop=True),len(raw)-len(d)
