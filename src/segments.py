"""Descriptive segmentation, with stability and PCA evidence."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score,adjusted_rand_score
from src.analysis import summarize

def segment(d,cfg):
    cols=['activity_days','driving_days','sessions','driven_km_drives','duration_minutes_drives']; idx=d.index[d.eligible]
    a=d.loc[idx,cols].copy(); a[cols[2:]]=np.log1p(a[cols[2:]])
    z=StandardScaler().fit_transform(a); seed=cfg['seed']; rows=[]; models={}
    for k in range(2,7):
        m=KMeans(n_clusters=k,n_init=10,random_state=seed).fit(z); models[k]=m; alt=KMeans(n_clusters=k,n_init=10,random_state=seed+11).fit(z)
        rows.append({'k':k,'silhouette':silhouette_score(z,m.labels_,sample_size=min(2500,len(z)),random_state=seed),'seed_stability_ari':adjusted_rand_score(m.labels_,alt.labels_)})
    ev=pd.DataFrame(rows); k=int(ev.sort_values('silhouette',ascending=False).iloc[0].k); m=models[k]
    d=d.copy(); d['cluster']='Review (excluded)'; d.loc[idx,'cluster']=[f'Segment {a+1}' for a in m.labels_]
    profiles=d[d.eligible].groupby('cluster')[cols].mean(); activity=profiles.activity_days.sort_values(); high_session=profiles.sessions.idxmax()
    names={c:f'{c}: balanced users' for c in profiles.index}
    names[activity.index[0]]=f'{activity.index[0]}: low activity'
    names[activity.index[-1]]=f'{activity.index[-1]}: active regulars'
    if high_session not in [activity.index[0],activity.index[-1]]: names[high_session]=f'{high_session}: frequent sessions'
    d['persona']=d.cluster.map(names).fillna('Review (excluded)')
    profile=summarize(d[d.eligible],'persona').merge(d[d.eligible].groupby('persona')[['driving_days','driven_km_drives','duration_minutes_drives']].mean().reset_index(),on='persona')
    pca=PCA(n_components=2); xy=pca.fit_transform(z); points=pd.DataFrame({'pc1':xy[:,0],'pc2':xy[:,1],'persona':d.loc[idx,'persona'].to_numpy(),'ID':d.loc[idx,'ID'].to_numpy()}).sample(min(1800,len(idx)),random_state=seed)
    return d,{'k':k,'silhouette':float(ev.loc[ev.k==k,'silhouette'].iloc[0]),'seed_stability_ari':float(ev.loc[ev.k==k,'seed_stability_ari'].iloc[0]),'pca_explained':float(pca.explained_variance_ratio_.sum())},{'cluster_profiles':profile,'cluster_selection':ev,'pca_points':points}
