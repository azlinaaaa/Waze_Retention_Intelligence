"""SQLite star schema, reconciliation and repeatable business query extracts."""
import sqlite3
from pathlib import Path
import pandas as pd

def build_warehouse(root,d,t,summary):
    root=Path(root); db=root/'data/waze.db'; tmp=db.with_suffix('.tmp');tmp.unlink(missing_ok=True)
    with sqlite3.connect(tmp) as con:
        con.execute('PRAGMA foreign_keys=ON')
        dim_cols={'dim_device':'device','dim_engagement':'engagement','dim_tenure':'tenure','dim_segment':'persona','dim_quality':'quality_status'}
        fact=d.copy()
        for name,col in dim_cols.items():
            values=sorted(d[col].dropna().unique()); key=col+'_key'
            con.execute(f'CREATE TABLE {name} ({key} INTEGER PRIMARY KEY,{col} TEXT NOT NULL UNIQUE)')
            con.executemany(f'INSERT INTO {name} VALUES (?,?)',enumerate(values,1)); lookup={v:i for i,v in enumerate(values,1)};fact[key]=fact[col].map(lookup); pd.DataFrame({key:list(lookup.values()),col:list(lookup.keys())}).to_csv(root/'data/processed'/f'{name}.csv',index=False)
        facts=['ID','churn','sessions','drives','total_sessions','n_days_after_onboarding','activity_days','driving_days','driven_km_drives','duration_minutes_drives','total_navigations_fav1','total_navigations_fav2','quality_flag_count','split']+[c+'_key' for c in dim_cols.values()]
        definitions=['ID INTEGER PRIMARY KEY','churn INTEGER CHECK (churn IN (0,1) OR churn IS NULL)']+[f'{c} REAL' for c in facts[2:13]]+['split TEXT NOT NULL']+[f'{c}_key INTEGER NOT NULL REFERENCES {name}({c}_key)' for name,c in dim_cols.items()]
        con.execute('CREATE TABLE fact_user_snapshot ('+','.join(definitions)+')')
        fact[facts].to_sql('fact_user_snapshot',con,if_exists='append',index=False);fact[facts].to_csv(root/'data/processed/fact_user_snapshot.csv',index=False)
        for k in [c+'_key' for c in dim_cols.values()]:con.execute(f'CREATE INDEX ix_fact_{k} ON fact_user_snapshot({k})')
        joins=' '.join(f'JOIN {name} USING ({c}_key)' for name,c in dim_cols.items())
        con.execute(f"CREATE VIEW v_users AS SELECT f.*, "+','.join(c for c in dim_cols.values())+f" FROM fact_user_snapshot f {joins}")
        con.execute('CREATE VIEW v_kpis AS SELECT COUNT(*) users, COUNT(churn) known, SUM(churn) churned, COUNT(churn)-SUM(churn) retained, COUNT(*)-COUNT(churn) unknown, AVG(churn) churn_rate FROM fact_user_snapshot')
        for name,df in t.items():
            if name!='fact_users':df.to_sql(name,con,index=False,if_exists='replace')
        con.execute('CREATE UNIQUE INDEX ix_scores_id ON scores(ID)'); con.execute('CREATE INDEX ix_scores_split_rank ON scores(split,rank)')
        con.execute('CREATE VIEW v_eligible_scores AS SELECT s.*, u.persona FROM scores s JOIN v_users u USING(ID)')
        # Verify before replacing the last successful database.
        assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'; assert not con.execute('PRAGMA foreign_key_check').fetchall()
        r=con.execute('SELECT users,known,churned FROM v_kpis').fetchone(); assert r==tuple(summary['kpis'][k] for k in ['users','known','churned'])
        results=root/'sql/results';results.mkdir(parents=True,exist_ok=True)
        for q in sorted((root/'sql').glob('q*.sql')):
            pd.read_sql_query(q.read_text(),con).to_csv(results/(q.stem+'.csv'),index=False)
        plan=con.execute("EXPLAIN QUERY PLAN SELECT * FROM scores WHERE split='unlabelled' ORDER BY rank LIMIT 100").fetchall()
        (results/'query_plan.txt').write_text('\n'.join(map(str,plan)))
    tmp.replace(db)
