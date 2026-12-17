"""Train-only model selection; validation policy; independently held-out evaluation."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler,OneHotEncoder,FunctionTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split,StratifiedKFold,GridSearchCV,cross_val_score
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier,RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.calibration import CalibratedClassifierCV,calibration_curve
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score,roc_auc_score,precision_score,recall_score,f1_score,accuracy_score,brier_score_loss,confusion_matrix,precision_recall_curve,roc_curve
from src.quality import NUM

ENGINEERED=['km_per_drive','minutes_per_drive','sessions_per_active_day','lifetime_sessions_per_day']
def features(d):
    x=d[NUM+['device']].copy()
    for col,a,b in [('km_per_drive','driven_km_drives','drives'),('minutes_per_drive','duration_minutes_drives','drives'),('sessions_per_active_day','sessions','activity_days'),('lifetime_sessions_per_day','total_sessions','n_days_after_onboarding')]:
        x[col]=x[a]/x[b].replace(0,np.nan)
    return x.replace([np.inf,-np.inf],np.nan)

def pipe(est,cols):
    num=[c for c in cols if c!='device']
    pre=ColumnTransformer([('numeric',Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True)),('scale',StandardScaler())]),num),('device',OneHotEncoder(handle_unknown='ignore',sparse_output=False),['device'])] if 'device' in cols else [('numeric',Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True)),('scale',StandardScaler())]),num)])
    return Pipeline([('prep',pre),('clf',est)])

def metrics(y,p,t):
    pred=(p>=t).astype(int); tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return dict(n=len(y),positive=int(np.sum(y)),accuracy=accuracy_score(y,pred),precision=precision_score(y,pred,zero_division=0),recall=recall_score(y,pred,zero_division=0),f1=f1_score(y,pred,zero_division=0),roc_auc=roc_auc_score(y,p) if len(np.unique(y))>1 else None,average_precision=average_precision_score(y,p) if np.sum(y)>0 else None,brier=brier_score_loss(y,p),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp),contact_rate=float(pred.mean()))

def bootstrap(y,p,t,n,seed):
    r=np.random.default_rng(seed); values=[]
    for _ in range(n):
        ix=r.integers(0,len(y),len(y)); a,b=y[ix],p[ix]
        if len(np.unique(a))>1: values.append(metrics(a,b,t))
    return {k:[float(np.quantile([i[k] for i in values],.025)),float(np.quantile([i[k] for i in values],.975))] for k in ['roc_auc','average_precision','recall','precision']}

def fit(d,cfg,quick=False):
    seed=cfg['seed']; allx=features(d); eligible=d[d.eligible & d.churn.notna()]; y=eligible.churn.astype(int); x=allx.loc[eligible.index]
    tr,rest=train_test_split(x.index,test_size=cfg['validation_fraction']+cfg['test_fraction'],stratify=y,random_state=seed)
    va,te=train_test_split(rest,test_size=cfg['test_fraction']/(cfg['validation_fraction']+cfg['test_fraction']),stratify=y.loc[rest],random_state=seed)
    cv=StratifiedKFold(3 if quick else 5,shuffle=True,random_state=seed)
    cols=NUM+ENGINEERED+['device']
    specs={
     'Prevalence baseline':(DummyClassifier(strategy='prior'),{},cols),
     'Activity-only logistic':(LogisticRegression(max_iter=1000,random_state=seed),{'clf__C':[.1,1]},['activity_days']),
     'Logistic regression':(LogisticRegression(max_iter=1000,random_state=seed),{'clf__C':[.03,.1,1],'clf__class_weight':[None,'balanced']},cols),
     'Decision tree':(DecisionTreeClassifier(random_state=seed),{'clf__max_depth':[3,6],'clf__min_samples_leaf':[30,80],'clf__class_weight':[None,'balanced']},cols),
     'Random forest':(RandomForestClassifier(n_estimators=100,n_jobs=1,random_state=seed),{'clf__max_depth':[6,12],'clf__min_samples_leaf':[15,40]},cols),
     'Histogram gradient boosting':(HistGradientBoostingClassifier(random_state=seed,max_iter=120),{'clf__max_leaf_nodes':[7,15],'clf__learning_rate':[.05,.1],'clf__l2_regularization':[1.]},cols)
    }
    results=[]; estimators={}
    for name,(e,g,c) in specs.items():
        if quick:g={k:v[:1] for k,v in g.items()}
        grid=GridSearchCV(pipe(e,c),g,cv=cv,scoring='average_precision',n_jobs=1,return_train_score=False)
        grid.fit(x.loc[tr],y.loc[tr]); estimators[name]=(grid.best_estimator_,c)
        i=grid.best_index_; results.append({'model':name,'cv_ap':float(grid.best_score_),'cv_sd':float(grid.cv_results_['std_test_score'][i]),'validation_ap':float(average_precision_score(y.loc[va],grid.predict_proba(x.loc[va])[:,1])),'parameters':str(grid.best_params_)})
    comparison=pd.DataFrame(results).sort_values('cv_ap',ascending=False).reset_index(drop=True); winner=comparison.iloc[0].model
    est,selected=estimators[winner]; model=CalibratedClassifierCV(est,cv=cv,method='sigmoid'); model.fit(x.loc[tr],y.loc[tr])
    pv=model.predict_proba(x.loc[va])[:,1]; pt=model.predict_proba(x.loc[te])[:,1]; yv=y.loc[va].to_numpy(); yt=y.loc[te].to_numpy()
    # Operational constraint is purely illustrative; use validation only.
    sweep=[]
    for t in np.r_[np.arange(.02,1,.01),1.01]:
        sweep.append({'threshold':float(round(t,2)),**metrics(yv,pv,t)})
    policy=pd.DataFrame(sweep); allowed=policy[policy.contact_rate<=cfg['contact_capacity']]; chosen=allowed.sort_values(['f1','recall','threshold'],ascending=[False,False,False]).iloc[0]; threshold=float(chosen.threshold)
    res=metrics(yt,pt,threshold); base=metrics(yt,np.repeat(y.loc[tr].mean(),len(te)),.5)
    # Same held-out score population; exact top-k capacity, deterministic ties via ID.
    ranks=pd.DataFrame({'ID':d.loc[te,'ID'].to_numpy(),'actual':yt,'score':pt}).sort_values(['score','ID'],ascending=[False,True]).reset_index(drop=True)
    ranks['rank']=np.arange(1,len(ranks)+1); ranks['decile']=np.ceil(ranks['rank']*10/len(ranks)).astype(int)
    capacity=[]
    for fraction in [.05,.10,.15,.20,.25,.30,.40,.50,1.]:
        k=max(1,int(np.floor(len(ranks)*fraction))); tp=int(ranks.iloc[:k].actual.sum()); rate=tp/k
        capacity.append({'capacity':fraction,'contacts':k,'true_churn':tp,'precision':rate,'recall':tp/int(ranks.actual.sum()),'lift':rate/ranks.actual.mean()})
    subgroup=[]
    for group in ['device','engagement','tenure']:
        for val,ix in d.loc[te].groupby(group).groups.items():
            pos=pd.Index(te).get_indexer(ix); subgroup.append({'group':group,'segment':str(val),**metrics(yt[pos],pt[pos],threshold)})
    importance=permutation_importance(model,x.loc[te],yt,n_repeats=3 if quick else 6,scoring='average_precision',random_state=seed,n_jobs=1)
    imp=pd.DataFrame({'feature':x.columns,'ap_drop':importance.importances_mean,'sd':importance.importances_std}).sort_values('ap_drop',ascending=False)
    # Train-fold ablation: assessing how dependent model quality is on same-snapshot activity.
    abl=[]
    for name,c in [('Activity only',['activity_days']),('Tenure, device and favourites',['n_days_after_onboarding','device','total_navigations_fav1','total_navigations_fav2']),('Raw only',NUM+['device']),('Raw and ratios',cols)]:
        lr=pipe(LogisticRegression(C=.1,max_iter=1000,random_state=seed),c); v=cross_val_score(lr,x.loc[tr],y.loc[tr],scoring='average_precision',cv=cv,n_jobs=1); abl.append({'feature_set':name,'cv_ap':v.mean(),'cv_sd':v.std()})
    splits=pd.DataFrame({'ID':d.ID,'split':np.where(d.eligible,'unlabelled','review')}); splits.loc[tr,'split']='train';splits.loc[va,'split']='validation';splits.loc[te,'split']='test'
    # Only holdout and eligible-unlabelled scores published; never pass off train scores as out-of-sample.
    unknown=d.index[d.eligible & d.churn.isna()]; scores=[]
    for split,idx,prob in [('test',te,pt),('unlabelled',unknown,model.predict_proba(allx.loc[unknown])[:,1] if len(unknown) else [])]:
        a=d.loc[idx,['ID','device','engagement','tenure','activity_days','churn']].copy(); a['split']=split;a['score']=prob;a['flag']=(a.score>=threshold).astype(int);a=a.sort_values(['score','ID'],ascending=[False,True]);a['rank']=np.arange(1,len(a)+1); scores.append(a)
    scored=pd.concat(scores,ignore_index=True)
    # Exact model-agnostic individual local explanation: replace one feature with its training median/mode.
    # Not causal, not additive; correlated features can move together.
    reason_rows=[]
    if len(unknown):
        top=scored[scored.split=='unlabelled'].head(100); u=d.reset_index().set_index('ID').loc[top.ID,'index'].to_numpy(); original=model.predict_proba(allx.loc[u])[:,1]
        for f in selected:
            pert=allx.loc[u].copy(); ref=x.loc[tr,f].mode().iloc[0] if f=='device' else x.loc[tr,f].median()
            pert[f]=ref; delta=original-model.predict_proba(pert)[:,1]
            for i,user in enumerate(top.ID): reason_rows.append({'ID':int(user),'feature':f,'observed':str(allx.loc[u[i],f]),'reference':str(ref),'score_delta':float(delta[i])})
    explanations=pd.DataFrame(reason_rows,columns=['ID','feature','observed','reference','score_delta'])
    precision,recall,_=precision_recall_curve(yt,pt); fpr,tpr,_=roc_curve(yt,pt); obs,pred=calibration_curve(yt,pt,n_bins=10,strategy='quantile')
    m={'winner':winner,'threshold':threshold,'test':res,'baseline':base,'ci':bootstrap(yt,pt,threshold,80 if quick else cfg['bootstrap_iterations'],seed),'train_n':len(tr),'validation_n':len(va),'test_n':len(te),'validation_contact_rate':float(chosen.contact_rate),'selected_features':selected,'selection':'CV average precision; sigmoid calibration on training only; validation F1 with illustrative contact ceiling; test evaluated after policy frozen'}
    tables={'comparison':comparison,'threshold_validation':policy,'capacity_test':pd.DataFrame(capacity),'subgroups_test':pd.DataFrame(subgroup),'importance':imp,'ablation':pd.DataFrame(abl),'splits':splits,'scores':scored,'explanations':explanations,'test_ranks':ranks,'pr_curve':pd.DataFrame({'recall':recall,'precision':precision}),'roc_curve':pd.DataFrame({'fpr':fpr,'tpr':tpr}),'calibration':pd.DataFrame({'mean_predicted':pred,'observed':obs})}
    return model,m,tables
