"""Run policy ablations and CPU microbenchmarks against released fixtures."""
import argparse,csv,hashlib,json,platform,statistics,sys,time
from dataclasses import asdict
from pathlib import Path
import numpy as np
from policy import Variant, first_confirmation, identity_scores, normalize

ROOT=Path(__file__).resolve().parents[1]
VARIANTS=[Variant('source_t060_s2',reset_invalid=False),Variant('strict_t060_s2'),
          Variant('single_t060_s1',streak=1),Variant('strict_t060_s3',streak=3),
          Variant('strict_t050_s2',threshold=.50),Variant('strict_t070_s2',threshold=.70),
          Variant('strict_t080_s2',threshold=.80),Variant('strict_t060_s2_margin008',margin=.08)]


def summarize(rows):
    known=[r for r in rows if r['truth']>=0];unknown=[r for r in rows if r['truth']<0]
    correct=sum(r['prediction']==r['truth'] for r in known)
    wrong=sum(r['prediction']>=0 and r['prediction']!=r['truth'] for r in known)
    unknown_accept=sum(r['prediction']>=0 for r in unknown)
    accepted=sum(r['prediction']>=0 for r in rows)
    precision=correct/accepted if accepted else 0
    recall=correct/len(known) if known else 0
    latency=[r['decision_frame']*100 for r in known if r['prediction']==r['truth']]
    return {'n':len(rows),'known_n':len(known),'unknown_n':len(unknown),'correct_known':correct,
            'wrong_known':wrong,'unknown_accepted':unknown_accept,'precision':precision,'recall':recall,
            'f1':2*precision*recall/(precision+recall) if precision+recall else 0,
            'unknown_false_accept_rate':unknown_accept/len(unknown) if unknown else None,
            'known_reject_rate':sum(r['prediction']<0 for r in known)/len(known) if known else None,
            'overall_correct_rate':(correct+len(unknown)-unknown_accept)/len(rows),
            'median_correct_decision_ms':float(np.median(latency)) if latency else None}


def bootstrap_precision_recall(rows,seed=119,iterations=1000):
    rng=np.random.default_rng(seed);vals=[];n=len(rows)
    # Resample complete episodes, keeping their frames together.
    for _ in range(iterations):
        s=summarize([rows[i] for i in rng.integers(0,n,n)])
        vals.append([s['f1'],s['overall_correct_rate']])
    lo,hi=np.quantile(vals,[.025,.975],axis=0)
    return {'method':'episode bootstrap percentile, 1000 resamples; synthetic distribution only',
            'f1_95_ci':[float(lo[0]),float(hi[0])],'overall_correct_95_ci':[float(lo[1]),float(hi[1])]}


def run(fixtures,out):
    fixtures,out=Path(fixtures),Path(out);out.mkdir(parents=True,exist_ok=True)
    meta=json.loads((fixtures/'episodes.json').read_text());byseed={}
    for r in meta:byseed.setdefault(r['seed'],[]).append(r)
    rows=[];data={}
    for seed,episodes in byseed.items():
        d=np.load(fixtures/f'fixture-{seed}.npz');data[seed]=d
        scores=identity_scores(d['queries'].reshape(-1,128),d['templates'],d['owners'],40).reshape(-1,12,40)
        for variant in VARIANTS:
            for i,e in enumerate(episodes):
                pred,frame=first_confirmation(scores[i],d['valid'][i],variant)
                rows.append({**e,'variant':variant.name,'prediction':pred if pred is not None else -1,
                             'decision_frame':frame if frame is not None else -1})
    with (out/'episode_results.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summaries=[];condition=[]
    for v in VARIANTS:
        group=[r for r in rows if r['variant']==v.name]
        summaries.append({'variant':asdict(v),**summarize(group),**bootstrap_precision_recall(group)})
        for c in sorted({r['condition'] for r in group}):
            condition.append({'variant':v.name,'condition':c,**summarize([r for r in group if r['condition']==c])})
    # CPU timing of the actual vector lookup, excluding generation and inference.
    rng=np.random.default_rng(49299);timing=[]
    for size in [10,40,100,250]:
        templates=normalize(rng.normal(size=(size*3,128)));owners=np.repeat(np.arange(size),3);q=normalize(rng.normal(size=(1,128)))
        for _ in range(30):identity_scores(q,templates,owners,size)
        durations=[]
        for _ in range(200):
            t=time.perf_counter_ns();identity_scores(q,templates,owners,size);durations.append((time.perf_counter_ns()-t)/1e6)
        timing.append({'roster_identities':size,'templates':size*3,'runs':200,'warmup_runs':30,
                       'median_ms':float(np.median(durations)),'p95_ms':float(np.quantile(durations,.95)),
                       'scope':'Python/NumPy CPU lookup only; not Android, model, camera, or lens latency'})
    result={'evaluation_track':'B','dataset':json.loads((fixtures/'manifest.json').read_text()),
            'environment':{'python':sys.version.split()[0],'numpy':np.__version__,'platform':platform.platform(),
                           'processor':platform.processor(),'source_commit':'a9e6d2c','date':'2026-12-03'},
            'variants':summaries,'conditions':condition,'timing':timing,
            'cost':{'provider_calls':0,'provider_tokens':0,'provider_api_fee_usd':0,
                    'scope':'This benchmark performs no model/API calls. Hardware, energy, development, hosting, and inference costs are not measured.'}}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'variants':[{k:v[k] for k in ['variant','f1','recall','unknown_false_accept_rate','median_correct_decision_ms']} for v in summaries],'timing':timing},indent=2))
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--fixtures',default=str(ROOT/'docs/study_materials/fixtures'));p.add_argument('--out',default=str(ROOT/'docs/results'));a=p.parse_args();run(a.fixtures,a.out)
