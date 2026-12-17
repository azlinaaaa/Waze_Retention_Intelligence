"""Generate a six-page, source-backed analytical decision brief."""
from pathlib import Path
import json
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[1]
def build(root=ROOT):
    root=Path(root);p=root/'data/processed';out=root/'report/Retention_Decision_Brief.pdf';s=json.loads((p/'summary.json').read_text());k=s['kpis'];m=s['machine_learning'];t=m['test'];e=s['experiment'];c=canvas.Canvas(str(out),pagesize=A4);W,H=A4
    navy='#173b4b';teal='#087f80';gray='#526e79';light='#e8f5f1';red='#c9654d'
    def text(txt,x,y,size=11,color=navy,bold=False):
        c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,txt)
    def para(txt,x,y,w=W-92,size=11,color=navy):
        style=ParagraphStyle('s',fontName='Helvetica',fontSize=size,leading=size*1.45,textColor=HexColor(color));q=Paragraph(txt,style);_,h=q.wrap(w,800);q.drawOn(c,x,y-h);return y-h
    def header(n,title,subtitle):
        text('RETENTION INTELLIGENCE',46,H-45,10,teal,True); y=H-78
        y=para('<b>'+title+'</b>',46,y,size=23);y-=8;y=para(subtitle,46,y,size=11,color=gray);c.setStrokeColor(HexColor('#dce7ea'));c.line(46,y-15,W-46,y-15);return y-31
    def foot(n):
        c.setStrokeColor(HexColor('#dce7ea'));c.line(46,42,W-46,42);text('Source: supplied educational Waze CSV | Independent synthetic case study',46,27,8,gray);text(str(n),W-55,27,8,gray);c.showPage()
    def img(name,y,h=220):
        f=root/'assets'/f'{name}.png';im=ImageReader(str(f));iw,ih=im.getSize();w=min(W-92,h*iw/ih);height=w*ih/iw;c.drawImage(im,46+(W-92-w)/2,y-height,width=w,height=height,mask='auto');return y-height-12
    def table(rows,widths,y,fs=10):
        tab=Table(rows,colWidths=widths);tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor(navy)),('TEXTCOLOR',(0,0),(-1,0),HexColor('#ffffff')),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),fs),('BOTTOMPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),9),('ROWBACKGROUNDS',(0,1),(-1,-1),[HexColor('#f2f7f7'),HexColor('#ffffff')]),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
        _,height=tab.wrap(W-92,800);tab.drawOn(c,46,y-height);return y-height-14
    def section(title,body,y):
        text(title,46,y,13,teal,True);return para(body,46,y-12)-20
    y=header(1,'Prioritise low-activity users for retention research','Executive decision brief | one synthetic monthly snapshot; dates unavailable')
    text('17.74%',46,y-31,34,teal,True);text('Observed churn',46,y-50,12,gray);text('14,999',230,y-31,34,navy,True);text('User records',230,y-50,12,gray);text('4.87x',420,y-31,34,red,True);text('Low vs high churn',420,y-50,12,gray)
    y-=80;y=img('engagement',y,234)
    y=section('Decision','Investigate low-activity users first. Low engagement records have 37.96% observed churn versus 7.80% for high engagement. No evidence establishes low engagement as a cause of churn.',y)
    y=section('Why this matters','The low-activity group contains 973 of 2,536 observed churn cases (38.4%) while only representing 2,563 of 14,299 known labels (17.9%). Device-related rates are nearly identical.',y)
    y=section('Recommendation','Approve only a research and experimentation plan: confirm temporal prediction windows, then evaluate an opt-in retention intervention with a randomized control. Do not deploy the snapshot classifier for real outreach.',y);foot(1)
    y=header(2,'Data quality changes the modelling population','Preserve all observed labels; quarantine suspect records from primary behavioural modelling.')
    audit=pd.read_csv(p/'quality_rules.csv');rows=[['Quality rule','Affected users']]+[[r.description,str(int(r.affected_records))] for r in audit.itertuples()];y=table(rows,[405,98],y,9)
    y=section('Distinct record disposition',f"{k['review']:,} unique records require review ({k['review']/k['users']:.1%}); rule counts overlap. {k['eligible']:,} users remain eligible, including {k['eligible_known']:,} labelled. The 700 unlabelled outcomes remain unknown.",y)
    y=img('quality_sensitivity',y,205)
    y=para('Low activity churn remains 36.58% on eligible rows vs 7.81% high activity. No raw values were fabricated or overwritten. This changes the modelling cohort; the earlier project metrics and revised metrics are not directly comparable.',46,y,size=10);foot(2)
    y=header(3,'Engagement remains associated after adjustment','Exploratory statistics: confidence intervals and effect sizes, not causal claims.')
    odds=pd.read_csv(p/'adjusted_odds.csv');rows=[['Adjusted contrast','Odds ratio','95% CI']]+[[r.contrast,f'{r.odds_ratio:.2f}',f'{r.ci_low:.2f} - {r.ci_high:.2f}'] for r in odds.itertuples() if r.contrast!='Intercept'];y=table(rows,[253,90,160],y)
    y=section('Statistical evidence','The exploratory logistic association adjusts for device, tenure and sessions on eligible labelled users. Low versus high activity has adjusted odds ratio 7.40 (95% CI 6.46-8.48). Odds are not risks. Same-snapshot measurement and unmeasured confounding prevent causal interpretation.',y)
    y=img('activity_distribution',y,225)
    y=section('Missing labels and robustness','The largest absolute standardized mean difference between labelled and unlabelled numeric features is about 0.065; small observed differences do not establish that labels are missing at random. Nine exploratory tests use Holm adjustment. An alternate engagement-band sensitivity table is included.',y);foot(3)
    y=header(4,'The ranking model improves on prevalence','Eligible labelled users only. Model tuning uses training folds, threshold selection uses validation, and the test set stays separate.')
    y=img('model_comparison',y,235)
    y=table([['Test measure','Result','Comparator'],['ROC-AUC',f"{t['roc_auc']:.3f}",'0.500 baseline'],['Average precision',f"{t['average_precision']:.3f}",f"{m['baseline']['average_precision']:.3f} baseline"],['Recall / precision',f"{t['recall']:.1%} / {t['precision']:.1%}",'Threshold 0.23'],['False negatives / positives',f"{t['fn']} / {t['fp']}",'2,662 test users']],[200,125,178],y)
    y=section('Interpretation',f"Selected logistic regression has test AP {t['average_precision']/m['baseline']['average_precision']:.2f}x prevalence. Recall is limited: {t['tp']} of {t['positive']} churn cases are detected. Bootstrap ROC-AUC 95% CI {m['ci']['roc_auc'][0]:.3f}-{m['ci']['roc_auc'][1]:.3f}. The data cannot validate future prediction.",y);foot(4)
    y=header(5,'Capacity and segmentation guide pilot design','Evaluate rank usefulness and customer profiles, not automatic targeting.')
    y=img('capacity',y,217)
    y=section('Illustrative capacity policy','Top 25% of test scores contain 207 of 429 churn cases (48.3% recall); precision 31.1%, or 1.93x test prevalence. The frozen validation threshold has 47.3% recall. Test ranking is a descriptive diagnostic, not a deployment decision.',y)
    y=img('personas',y,190)
    y=para('K-means selected two groups (silhouette 0.269; seed stability ARI 0.999). Separation is modest; the names summarise average behaviour rather than proven customer identities.',46,y,size=10);foot(5)
    y=header(6,'Run an experiment before deploying outreach','All campaign values are assumptions; the source contains no revenue or campaign outcomes.')
    sc=pd.read_csv(p/'campaign_scenarios.csv');rows=[['Scenario','Uplift','Retained','Net benefit (RM)']]+[[r.scenario,f'{r.incremental_uplift:.0%}',f'{r.retained:.0f}',f'{r.net_benefit:,.0f}'] for r in sc.itertuples()];y=table(rows,[130,100,100,173],y)
    y=para('Assumptions: 1,000 contacts; RM50 value per incremental retention; RM2 contact cost. Break-even incremental lift is 4%. No achieved savings are claimed.',46,y,size=11)-16
    y=section('Experiment design',f"Randomize eligible, opted-in users to intervention and holdout; assume 70% baseline retention and 5 percentage-point minimum detectable lift. Two-sided 5% alpha and 80% power imply {e['n_per_arm']:,} users per arm, or {e['n_with_10pct_loss_per_arm']:,} with 10% anticipated loss. Recalculate with actual longitudinal baseline.",y)
    y=section('Rollout gates','Weeks 1-2: product analytics validates timestamped feature and outcome windows. Weeks 3-4: growth and privacy teams approve eligibility, consent and guardrails. Run a 30-day randomized experiment only after baseline and sample-size checks. Evaluate intention-to-treat difference, confidence interval and opt-out rate. Scale only with positive incremental value and guardrail clearance.',y)
    y=section('What the project cannot establish','No real customer behaviour, causal churn drivers, future prediction performance, real uplift, revenue or production integration. No native Power BI file is claimed; a semantic model import kit (Desktop validation pending) and offline browser dashboard are supplied.',y);foot(6);c.save()
if __name__=='__main__':build()
