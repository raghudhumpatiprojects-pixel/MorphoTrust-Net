"""Independent standard-library consistency checks for published aggregate tables.
No per-cell predictions, weights, patient IDs, network, training or inference.
This does NOT recompute grouped bootstrap intervals from the private sample data.
"""
from pathlib import Path
from collections import defaultdict
import csv, json, math, statistics
ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'
SEEDS = {20261217, 20261218, 20261219}
MODELS = {'custom_cnn','resnet18','densenet121','efficientnet_b0','mobilenet_v3_large','full','visual_only','rgb_twin','ungated','no_alignment'}
DOMAINS = {'internal_test':(460,108,254,206),'external_herlev':(881,521,238,643)}

def load_csv(name):
    with (RESULTS/name).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))
def load_json(name):
    return json.loads((RESULTS/name).read_text(encoding='utf-8'))
def require(condition, msg):
    if not condition:
        raise ValueError(msg)
def close(a,b,message,tol=1e-10):
    require(math.isclose(float(a),float(b),abs_tol=tol,rel_tol=tol),f'{message}: {a} != {b}')
def safe(n,d):
    return n/d if d else 0.0
def confusion_metrics(tn,fp,fn,tp):
    require(all(isinstance(v,int) and v>=0 for v in (tn,fp,fn,tp)),'negative/noninteger counts')
    n=tn+fp+fn+tp
    require(n>0,'empty confusion matrix')
    sens=safe(tp,tp+fn);spec=safe(tn,tn+fp);precision=safe(tp,tp+fp)
    f_pos=safe(2*tp,2*tp+fp+fn);f_neg=safe(2*tn,2*tn+fn+fp)
    return {'accuracy':(tn+tp)/n,'macro_f1':(f_pos+f_neg)/2,
            'abnormal_f1':f_pos,'sensitivity':sens,'specificity':spec,'precision':precision,
            'balanced_accuracy':(sens+spec)/2}
def mean_sd(rows,k):
    vals=[float(x[k]) for x in rows if x[k]!='' and math.isfinite(float(x[k]))]
    require(len(vals)>0,'no observations '+k)
    return statistics.mean(vals),statistics.stdev(vals) if len(vals)>1 else 0.0

def run():
    checks=[]
    c=load_csv('cohort_flow.csv')
    require(sum(int(r['cells']) for r in c)==3928 and sum(int(r['connected_groups']) for r in c)==1259,'cohort totals')
    for r in c:
        require(int(r['cells'])==int(r['negative_benign'])+int(r['abnormal']),'class totals')
    require(sum(int(r['records']) for r in load_csv('withheld_record_counts.csv'))+3928==16500,'original record total')
    checks.append('cohort and withheld counts')
    rows=load_csv('classification_per_run.csv')
    require(len(rows)==60,'60 evaluations')
    keys=set()
    by=defaultdict(list)
    for r in rows:
        model,split,seed=r['model'],r['split'],int(r['seed'])
        require(model in MODELS and split in DOMAINS and seed in SEEDS,'unexpected run')
        k=(model,split,seed);require(k not in keys,'duplicate evaluation');keys.add(k)
        n,g,neg,pos=DOMAINS[split]
        tn,fp,fn,tp=(int(r[x]) for x in ('tn','fp','fn','tp'))
        require(int(r['cells'])==n and int(r['groups'])==g and tn+fp==neg and tp+fn==pos,'cohort confusion counts')
        for metric,v in confusion_metrics(tn,fp,fn,tp).items():
            close(r[metric],v,f'{k} {metric}')
        require(int(r['raw_vs_calibrated_binary_disagreement'])==0,'temperature altered classification')
        by[(model,split)].append(r)
    require(sum(int(r['cells']) for r in rows)==40230,'prediction count')
    summary=load_csv('classification_summary.csv')
    require(len(summary)==20,'20 model-domain summaries')
    for r in summary:
        sub=by[(r['model'],r['split'])]
        require(len(sub)==int(r['seeds'])==3,'missing seed')
        for metric in ['accuracy','macro_f1','abnormal_f1','sensitivity','specificity','precision','balanced_accuracy','roc_auc','average_precision']:
            m,sd=mean_sd(sub,metric);close(r[metric+'_mean'],m,metric+' mean');close(r[metric+'_sd'],sd,metric+' sd')
    checks.append('60 confusion matrices, 20 classification summaries and 40,230 prediction rows')
    # Primary point effect and all reported paired point estimates; intervals are stored evidence only.
    contrast=load_csv('paired_macro_f1_contrasts.csv'); require(len(contrast)==18,'18 contrasts')
    for r in contrast:
        split,comp=r['split'],r['comparator']
        delta=mean_sd(by[('full',split)],'macro_f1')[0]-mean_sd(by[(comp,split)],'macro_f1')[0]
        close(delta,r['point_delta'],r['contrast'])
        require(int(r['draws'])==2000 and int(r['valid_draws'])+int(r['skipped_draws'])==2000,'bootstrap metadata')
        require(float(r['lower'])<=float(r['upper']),'interval ordering')
    p=load_json('verified_primary_endpoint.json')
    require(p['split']=='external_herlev' and p['comparator']=='efficientnet_b0' and p['role']=='primary','primary identity')
    close(p['point_delta'],mean_sd(by[('full','external_herlev')],'macro_f1')[0]-mean_sd(by[('efficientnet_b0','external_herlev')],'macro_f1')[0],'primary contrast')
    require(p['upper']<0 and p['valid_draws']==2000,'negative result or metadata changed')
    checks.append('18 paired point contrasts and stored primary interval metadata (no bootstrap resampling)')
    cal=load_csv('calibration_per_run.csv');require(len(cal)==60,'calibration rows')
    cb=defaultdict(list)
    for r in cal:
        require(0.05-1e-9<=float(r['temperature'])<=20+1e-9,'temperature bounds')
        cb[(r['model'],r['split'])].append(r)
    for r in load_csv('calibration_summary.csv'):
        sub=cb[(r['model'],r['split'])]
        for k in ['temperature','raw_brier','calibrated_brier','raw_unweighted_nll','calibrated_unweighted_nll','raw_positive_probability_ece_15','calibrated_positive_probability_ece_15','standard_confidence_aurc','disagreement_aware_confidence_aurc']:
            if r[k+'_mean']=='':continue
            m,sd=mean_sd(sub,k);close(m,r[k+'_mean'],k+' mean');close(sd,r[k+'_sd'],k+' sd')
    checks.append('60 calibration rows and summary metrics')
    sr=load_csv('selective_decisions_per_run.csv');require(len(sr)==168,'selective operating points')
    sb=defaultdict(list)
    for r in sr:
        n,g,neg,pos=DOMAINS[r['split']]
        nret,ndef=int(r['retained_cells']),int(r['deferred_cells'])
        require(nret+ndef==n,'retained plus deferred count')
        close(r['coverage'],nret/n,'coverage')
        require(0<=int(r['deferred_abnormal'])<=pos,'deferred abnormal')
        if nret:
            close(r['retained_risk'],int(r['retained_errors'])/nret,'retained risk')
        sb[(r['model'],r['split'],r['score'],r['nominal_validation_coverage'])].append(r)
    for r in load_csv('selective_summary.csv'):
        sub=sb[(r['model'],r['split'],r['score'],r['nominal_validation_coverage'])]
        require(len(sub)==3,'selective summary seeds')
        for k in ['coverage','retained_risk','retained_cells','deferred_cells','negative_class_coverage','abnormal_class_coverage','deferred_abnormal','retained_abnormal_false_negatives']:
            if r[k+'_mean']=='':continue
            m,sd=mean_sd(sub,k);close(m,r[k+'_mean'],k+' mean')
            if r[k+'_sd']!='':close(sd,r[k+'_sd'],k+' sd')
    checks.append('168 selective operating points, coverage/risk arithmetic, and summaries')
    require(len(load_csv('recomputed_reliability_bins.csv'))==1800,'reliability bins')
    require(len(load_csv('recomputed_aurc.csv'))==144,'AURC records')
    require(len(load_csv('epoch_history.csv'))==171,'proposed epoch records')
    checks.append('reliability, AURC, and training-history row totals')
    print('\n'.join('PASS: '+x for x in checks))
    print(f"Primary external effect: {100*p['point_delta']:.2f} pp; stored 95% CI [{100*p['lower']:.2f}, {100*p['upper']:.2f}] pp")
    print('Scope: consistency checks on released aggregates only; no new model inference, training or grouped-bootstrap computation.')
    return checks

if __name__=='__main__':
    run()
