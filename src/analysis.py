"""Descriptive evidence, uncertainty, missingness and sensitivity."""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency,mannwhitneyu,norm
from scipy.special import expit
from scipy.optimize import minimize
from src.quality import NUM

def wilson(k,n):
    if not n: return (None,None)
    p=k/n; z=1.95996398454; den=1+z*z/n
    mid=(p+z*z/(2*n))/den
    rad=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return float(mid-rad),float(mid+rad)

def summarize(df,cols):
    if isinstance(cols,str): cols=[cols]
    g=df.groupby(cols,dropna=False,observed=True).agg(users=('ID','count'),known=('churn','count'),churned=('churn','sum'),avg_sessions=('sessions','mean'),avg_activity=('activity_days','mean')).reset_index()
    g['churned']=g.churned.astype(int)
    g['unknown']=g.users-g.known
    g['churn_rate']=g.churned/g.known.replace(0,np.nan)
    g[['ci_low','ci_high']]=pd.DataFrame([wilson(k,n) for k,n in zip(g.churned,g.known)],index=g.index)
    return g

def analyse(d,cfg):
    known=d[d.churn.notna()].copy(); n=len(known); total=len(d); churn=int(known.churn.sum())
    kpis=dict(users=total,known=n,churned=churn,retained=n-churn,unknown=total-n,churn_rate=churn/n,retention_rate=1-churn/n,ci=wilson(churn,n),eligible=int(d.eligible.sum()),review=int((~d.eligible).sum()),eligible_known=int((d.eligible&d.churn.notna()).sum()))
    groups={name:summarize(d,name) for name in ['engagement','device','tenure','quality_status']}
    groups['device_engagement']=summarize(d,['device','engagement'])
    groups['tenure_engagement']=summarize(d,['tenure','engagement'])
    groups['quality_sensitivity']=pd.concat([summarize(d,'engagement').assign(cohort='All observed'),summarize(d[d.eligible],'engagement').assign(cohort='Eligible only')],ignore_index=True)
    sens=[]
    for low,mid in [(3,10),(5,15),(7,20)]:
        tmp=d.assign(band=pd.cut(d.activity_days,[-1,low,mid,31],labels=['Low','Medium','High']))
        t=summarize(tmp,'band').assign(low_max=low,medium_max=mid); sens.append(t)
    groups['band_sensitivity']=pd.concat(sens,ignore_index=True)
    missing=[]
    for c in NUM:
        a=d.loc[d.churn.notna(),c].dropna(); b=d.loc[d.churn.isna(),c].dropna()
        pooled=np.sqrt((a.var()+b.var())/2); missing.append({'feature':c,'known_mean':float(a.mean()),'unknown_mean':float(b.mean()),'standardized_mean_difference':float((b.mean()-a.mean())/pooled) if pooled else 0.})
    groups['missingness']=pd.DataFrame(missing)
    groups['distribution']=pd.DataFrame([{'feature':c,'outcome':lab,'count':int(s.count()),'median':float(s.median()),'q1':float(s.quantile(.25)),'q3':float(s.quantile(.75))} for c in NUM for lab,s in known.groupby('label')[c]])
    groups['correlation']=known[NUM].corr(method='spearman').rename_axis('feature').reset_index()
    tests=[]
    for c in ['device','engagement','tenure','quality_status']:
        tab=pd.crosstab(known[c],known.churn)
        chi,p,_,exp=chi2_contingency(tab,correction=False); effect=np.sqrt(chi/(tab.values.sum()*min(tab.shape[0]-1,tab.shape[1]-1)))
        tests.append(dict(hypothesis=c+' vs churn',method='Pearson chi-square',p_value=float(p),effect_size=float(effect),effect='Cramer V',min_expected=float(exp.min())))
    for c in ['activity_days','driving_days','sessions','driven_km_drives','n_days_after_onboarding']:
        a=known.loc[known.churn==1,c].dropna(); b=known.loc[known.churn==0,c].dropna(); u,p=mannwhitneyu(a,b)
        tests.append(dict(hypothesis=c+' by outcome',method='Mann-Whitney U',p_value=float(p),effect_size=float(2*u/(len(a)*len(b))-1),effect='Rank-biserial',min_expected=None))
    t=pd.DataFrame(tests); order=np.argsort(t.p_value); vals=t.p_value.to_numpy()[order]; adj=np.maximum.accumulate(vals*(len(vals)-np.arange(len(vals)))).clip(0,1); t['holm_p']=0.; t.loc[t.index[order],'holm_p']=adj; groups['hypotheses']=t
    # Exploratory adjusted associations; contrasts, not causal. Fit on complete eligible labelled records.
    v=known[known.eligible].copy(); X=np.column_stack([np.ones(len(v)),v.engagement.eq('Low').astype(float),v.engagement.eq('Medium').astype(float),v.device.eq('Android').astype(float),v.n_days_after_onboarding/365,v.sessions/100]); y=v.churn.astype(int).to_numpy()
    def obj(b):
        eta=X@b; return float(np.logaddexp(0,eta).sum()-y@eta),X.T@(expit(eta)-y)
    opt=minimize(obj,np.zeros(X.shape[1]),jac=True,method='BFGS')
    beta=opt.x; p=expit(X@beta); cov=np.linalg.pinv(X.T@(X*(p*(1-p))[:,None])); se=np.sqrt(np.diag(cov))
    groups['adjusted_odds']=pd.DataFrame({'contrast':['Intercept','Low vs high activity','Medium vs high activity','Android vs iPhone','Per additional tenure year','Per 100 sessions'],'odds_ratio':np.exp(beta),'ci_low':np.exp(beta-1.96*se),'ci_high':np.exp(beta+1.96*se),'p_value':2*norm.sf(abs(beta/se))})
    groups['adjusted_odds']['converged']=bool(opt.success or np.linalg.norm(opt.jac)<.001)
    return kpis,groups
