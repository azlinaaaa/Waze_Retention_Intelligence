"""Rebuild figures from the current output tables."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
ROOT=Path(__file__).resolve().parents[1]
NAVY='#173b4b'; TEAL='#087f80'; RED='#c9654d'; GRAY='#829ba4'; GOLD='#c68c3d'
def build(root=ROOT):
    root=Path(root); p=root/'data/processed'; dest=root/'assets';dest.mkdir(exist_ok=True)
    def read(f):return pd.read_csv(p/f'{f}.csv')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.titlesize':14,'axes.titleweight':'bold','axes.labelcolor':NAVY,'text.color':NAVY,'xtick.color':NAVY,'ytick.color':NAVY,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white'})
    def save(fig,name):
        fig.tight_layout();fig.savefig(dest/f'{name}.png',dpi=155,bbox_inches='tight',facecolor='white');plt.close(fig)
    e=read('engagement').set_index('engagement').loc[['Low','Medium','High']].reset_index()
    fig,ax=plt.subplots(figsize=(7.5,3.7));x=np.arange(3);v=e.churn_rate.to_numpy();err=[v-e.ci_low.to_numpy(),e.ci_high.to_numpy()-v];ax.bar(x,v,color=[RED,GOLD,TEAL],yerr=err,capsize=4,width=.58);ax.set_xticks(x,[f'{a}\n(n={b:,})' for a,b in zip(e.engagement,e.known)]);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylim(0,.47);ax.set_ylabel('Observed churn');ax.set_title('Churn varies sharply by activity level',loc='left')
    for i,a in enumerate(v):ax.text(i,a+.035,f'{a:.1%}',ha='center',weight='bold')
    save(fig,'engagement')
    fig,ax=plt.subplots(figsize=(7.5,3.7));s=read('quality_sensitivity');a=s.pivot(index='engagement',columns='cohort',values='churn_rate').loc[['Low','Medium','High']];a.plot.bar(ax=ax,color=[GRAY,TEAL],width=.65);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylim(0,.45);ax.set_xlabel('');ax.tick_params(axis='x',rotation=0);ax.set_title('Engagement gap survives quality exclusions',loc='left');ax.legend(frameon=False);save(fig,'quality_sensitivity')
    fig,ax=plt.subplots(figsize=(8,4.4));m=read('comparison').sort_values('cv_ap');ax.barh(m.model,m.cv_ap,xerr=m.cv_sd,color=[TEAL if n==m.iloc[-1].model else GRAY for n in m.model],capsize=3);ax.set_xlim(0,.48);ax.set_xlabel('Training CV average precision');ax.set_title('Model comparison with fold variation',loc='left');save(fig,'model_comparison')
    fig,ax=plt.subplots(figsize=(7.5,3.7));cap=read('capacity_test');ax.plot(cap.capacity,cap.recall,marker='o',color=TEAL,label='Share of churn captured');ax.plot(cap.capacity,cap.precision,marker='s',color=RED,label='Precision');ax.axvline(.25,color=GRAY,ls='--',label='Illustrative 25% capacity');ax.set(xlabel='Share of held-out users contacted',ylabel='Rate',ylim=(0,1.02));ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1));ax.legend(loc='best',frameon=False);ax.set_title('Capacity trades precision for coverage',loc='left');save(fig,'capacity')
    fig,ax=plt.subplots(figsize=(7.5,3.8));r=read('pr_curve');summ=json.loads((p/'summary.json').read_text());ax.plot(r.recall,r.precision,color=TEAL,label='Calibrated classifier');ax.axhline(summ['machine_learning']['baseline']['average_precision'],color=GRAY,ls='--',label='Test prevalence');ax.set(xlabel='Recall',ylabel='Precision',xlim=(0,1),ylim=(0,1));ax.legend(frameon=False);ax.set_title('Held-out precision-recall curve',loc='left');save(fig,'pr')
    fig,ax=plt.subplots(figsize=(7.5,3.8));r=read('calibration');ax.plot(r.mean_predicted,r.observed,color=TEAL,marker='o');ax.plot([0,1],[0,1],color=GRAY,ls='--');ax.set(xlabel='Mean model score',ylabel='Observed share',xlim=(0,1),ylim=(0,1));ax.set_title('Held-out score calibration',loc='left');save(fig,'calibration')
    fig,ax=plt.subplots(figsize=(7.5,4));pts=read('pca_points')
    for i,(name,g) in enumerate(pts.groupby('persona')):ax.scatter(g.pc1,g.pc2,s=12,alpha=.40,color=[TEAL,RED,GOLD,GRAY][i%4],label=name)
    ax.set(xlabel='Principal component 1',ylabel='Principal component 2');ax.set_title('Behavioural clusters in a PCA projection',loc='left');ax.legend(loc='best',frameon=False,fontsize=9);save(fig,'clusters')
    fig,ax=plt.subplots(figsize=(7.5,4));a=read('cluster_profiles');x=np.arange(len(a));ax.bar(x,a.churn_rate,color=[TEAL,RED,GOLD,GRAY][:len(x)],width=.55);ax.set_xticks(x,[n.split(': ')[-1] for n in a.persona]);ax.set_ylim(0,max(a.churn_rate)*1.35);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_ylabel('Observed churn');ax.set_title('Selected customer personas',loc='left')
    for i,v in enumerate(a.churn_rate):ax.text(i,v+.012,f'{v:.1%}',ha='center',weight='bold')
    save(fig,'personas')
    fig,ax=plt.subplots(figsize=(8,4.5));i=read('importance').head(10).sort_values('ap_drop');ax.barh(i.feature,i.ap_drop,xerr=i.sd,color=TEAL,capsize=2);ax.set_xlabel('Average precision drop');ax.set_title('Held-out permutation importance',loc='left');save(fig,'importance')
    fig,ax=plt.subplots(figsize=(8,7));t=read('correlation').set_index('feature');im=ax.imshow(t,vmin=-1,vmax=1,cmap='RdBu_r');labels=[a.replace('total_navigations_','fav_').replace('duration_minutes_drives','duration').replace('n_days_after_onboarding','tenure_days').replace('driven_km_drives','distance') for a in t.index];ax.set_xticks(range(len(t)),labels,rotation=45,ha='right',fontsize=9);ax.set_yticks(range(len(t)),labels,fontsize=9);fig.colorbar(im,ax=ax,shrink=.8);ax.set_title('Spearman correlations among usage features',loc='left');save(fig,'correlation')
    d=read('fact_users');fig,ax=plt.subplots(figsize=(7.5,3.7))
    for name,col in [('churned',RED),('retained',TEAL)]:
        vals=d.loc[d.label==name,'activity_days']; ax.hist(vals,bins=np.arange(-.5,32.5),density=True,histtype='step',color=col,label=name.capitalize(),lw=2)
    ax.set(xlabel='Active days',ylabel='Density');ax.legend(frameon=False);ax.set_title('Activity distributions by observed outcome',loc='left');save(fig,'activity_distribution')
if __name__=='__main__':build()
