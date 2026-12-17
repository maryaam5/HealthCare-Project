"""Compare three miners with identical transactions. Default uses Member 3's actual functions.
--backend native runs independent reference implementations instead. No database required.
"""
import argparse,csv,hashlib,json,os,platform,random,statistics,subprocess,sys,threading,time
from pathlib import Path
from fractions import Fraction
from itertools import combinations
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data/processed/member3'
SUPPORTS=[.10,.05,.02,.01]; CONFIDENCES=[.50,.60,.70,.80]; ALGORITHMS=['apriori','fpgrowth','eclat']

def read_csv(path):
    with path.open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def load_transactions():
    rows=read_csv(DATA/'transactions.csv')
    assert len({r['encounter_key'] for r in rows})==len(rows)
    baskets=[tuple(sorted(set(map(str,json.loads(r['items']))))) for r in rows]
    assert all(b and len(b)==int(r['item_count']) for b,r in zip(baskets,rows))
    return baskets

def worker(backend,algorithm,support):
    import psutil
    from eclat_model import run_eclat
    if backend=='native':
        from member4_native import apriori_native,fpgrowth_native
    else:
        import pandas as pd
        from mlxtend.preprocessing import TransactionEncoder
        from apriori_model import run_apriori
        from fpgrowth_model import run_fpgrowth
    baskets=load_transactions(); process=psutil.Process(); baseline=process.memory_info().rss; peak=[baseline]; stop=threading.Event()
    def sample():
        while not stop.wait(.002): peak[0]=max(peak[0],process.memory_info().rss)
    monitor=threading.Thread(target=sample,daemon=True); monitor.start(); start=time.perf_counter()
    try:
        if algorithm=='eclat': result=run_eclat(baskets,support)
        elif backend=='native': result=(apriori_native if algorithm=='apriori' else fpgrowth_native)(baskets,support)
        else:
            enc=TransactionEncoder(); matrix=pd.DataFrame.sparse.from_spmatrix(enc.fit(baskets).transform(baskets,sparse=True),columns=enc.columns_)
            frame=(run_apriori if algorithm=='apriori' else run_fpgrowth)(matrix,support)
            result={tuple(sorted(i)):round(float(s)*len(baskets)) for s,i in zip(frame['support'],frame['itemsets'])}
        elapsed=time.perf_counter()-start; peak[0]=max(peak[0],process.memory_info().rss)
    finally: stop.set(); monitor.join()
    print(json.dumps(dict(seconds=elapsed,baseline_mib=baseline/2**20,peak_rss_mib=peak[0]/2**20,additional_peak_mib=(peak[0]-baseline)/2**20,itemsets=[[list(k),v] for k,v in sorted(result.items())])))

def rules(itemsets,n,confidence):
    threshold=Fraction(str(confidence)); result={}
    for union,count in itemsets.items():
        for size in range(1,len(union)):
            for a in combinations(union,size):
                b=tuple(i for i in union if i not in a); ca,cb=itemsets[a],itemsets[b]
                if count*threshold.denominator>=ca*threshold.numerator: result[a,b]=(count/n,count/ca,count*n/(ca*cb))
    return result

def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main(backend,repeats):
    out=ROOT/'results/member4'/backend; out.mkdir(parents=True,exist_ok=True)
    baskets=load_transactions(); n=len(baskets)
    labels={r['item_key']:r['item_type']+': '+r['description'] for r in read_csv(DATA/'item_catalog.csv')}
    describe=lambda items:' | '.join(labels[i] for i in items)
    old={(float(r['min_support']),float(r['min_confidence'])):r for r in read_csv(ROOT/'results/member3/threshold_comparison.csv')}
    raw=[]; summary=[]; checks=[]
    for support in SUPPORTS:
        outputs={}
        for repeat in range(1,repeats+1):
            order=ALGORITHMS.copy(); random.Random(4200+repeat).shuffle(order)
            for algorithm in order:
                proc=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker','--backend',backend,'--algorithm',algorithm,'--support',str(support)],capture_output=True,text=True)
                if proc.returncode: raise RuntimeError(proc.stderr)
                payload=json.loads(proc.stdout); found={tuple(k):v for k,v in payload.pop('itemsets')}
                assert algorithm not in outputs or outputs[algorithm]==found
                outputs[algorithm]=found; raw.append(dict(backend=backend,min_support=support,algorithm=algorithm,repeat=repeat,**payload,itemsets=len(found)))
                print(f'{support:.0%} {algorithm} #{repeat}: {payload["seconds"]:.3f}s, {len(found)} itemsets',flush=True)
        match=outputs['apriori']==outputs['fpgrowth']==outputs['eclat']; assert match,f'Itemsets differ at {support}'
        for algorithm in ALGORITHMS:
            samples=[r for r in raw if r['min_support']==support and r['algorithm']==algorithm]
            med=lambda k:statistics.median(r[k] for r in samples)
            summary.append(dict(backend=backend,min_support=support,algorithm=algorithm,repeats=repeats,median_seconds=med('seconds'),min_seconds=min(r['seconds'] for r in samples),max_seconds=max(r['seconds'] for r in samples),median_peak_rss_mib=med('peak_rss_mib'),median_additional_peak_mib=med('additional_peak_mib'),itemsets=len(outputs[algorithm])))
        for confidence in CONFIDENCES:
            rr={a:rules(v,n,confidence) for a,v in outputs.items()}; rule_match=rr['apriori']==rr['fpgrowth']==rr['eclat']; assert rule_match
            prior=old[support,confidence]; prior_match=all(len(outputs[a])==int(prior[a+'_itemsets']) and len(rr[a])==int(prior[a+'_rules']) for a in ['apriori','fpgrowth'])
            checks.append(dict(min_support=support,min_confidence=confidence,**{a+'_itemsets':len(outputs[a]) for a in ALGORITHMS},**{a+'_rules':len(rr[a]) for a in ALGORITHMS},itemsets_match=match,rules_match=rule_match,member3_counts_match=prior_match))
            if support==.05 and confidence==.60:
                found=outputs['eclat']; r=rr['eclat']
                write_csv(out/'eclat_itemsets.csv',[dict(support=c/n,itemsets=json.dumps(list(k)),item_count=len(k),descriptions=describe(k),support_count=c) for k,c in sorted(found.items(),key=lambda x:(-x[1],x[0]))])
                write_csv(out/'eclat_rules.csv',[dict(antecedents=json.dumps(list(a)),consequents=json.dumps(list(b)),antecedent_description=describe(a),consequent_description=describe(b),support=v[0],confidence=v[1],lift=v[2]) for (a,b),v in sorted(r.items(),key=lambda x:(-x[1][2],-x[1][1],x[0]))])
                archived=[]
                for a in ['apriori','fpgrowth']:
                    prev={tuple(sorted(map(str,json.loads(x['itemsets'])))):round(float(x['support'])*n) for x in read_csv(ROOT/'results/member3'/f'{a}_itemsets.csv')}
                    pr={(tuple(sorted(map(str,json.loads(x['antecedents'])))),tuple(sorted(map(str,json.loads(x['consequents']))))):tuple(float(x[k]) for k in ['support','confidence','lift']) for x in read_csv(ROOT/'results/member3'/f'{a}_rules.csv')}
                    archived.append(dict(algorithm=a,itemsets_match=prev==found,rules_match=pr.keys()==r.keys() and all(all(abs(x-y)<1e-10 for x,y in zip(pr[k],r[k])) for k in r)))
                write_csv(out/'archived_baseline_validation.csv',archived)
        write_csv(out/'benchmark_runs.csv',raw); write_csv(out/'benchmark_summary.csv',summary); write_csv(out/'threshold_comparison.csv',checks)
    import importlib.metadata as md
    metadata=dict(backend=backend,python=sys.version,platform=platform.platform(),logical_cpus=os.cpu_count(),transactions=n,unique_items=len({i for b in baskets for i in b}),mean_items=statistics.mean(map(len,baskets)),sha256=hashlib.sha256((DATA/'transactions.csv').read_bytes()).hexdigest(),repeats=repeats,packages={p:md.version(p) for p in (['numpy','psutil'] if backend=='native' else ['numpy','psutil','pandas','mlxtend'])},timing='Mining including algorithm-specific input representation; excludes imports, CSV loading, rules and exports.',memory='Additional sampled process RSS above loaded-input baseline, 2 ms interval; brief peaks may be missed. Full RSS also recorded.')
    (out/'environment.json').write_text(json.dumps(metadata,indent=2))
    from visualize_member4 import visualize
    visualize(out)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--backend',choices=['native','member3'],default='member3'); p.add_argument('--repeats',type=int,default=3); p.add_argument('--worker',action='store_true'); p.add_argument('--algorithm',choices=ALGORITHMS); p.add_argument('--support',type=float); a=p.parse_args()
    if a.worker: worker(a.backend,a.algorithm,a.support)
    else:
        if a.repeats<1: p.error('repeats must be positive')
        main(a.backend,a.repeats)
