"""Run ECLAT independently and export clinical itemsets/rules."""
import argparse,json
from benchmark_member4 import ROOT,DATA,load_transactions,read_csv,write_csv,rules
from eclat_model import run_eclat

def main(support,confidence):
    if not 0<confidence<=1: raise ValueError('Confidence must be in (0,1]')
    baskets=load_transactions(); n=len(baskets); found=run_eclat(baskets,support); rr=rules(found,n,confidence)
    labels={r['item_key']:r['item_type']+': '+r['description'] for r in read_csv(DATA/'item_catalog.csv')}
    describe=lambda items:' | '.join(labels[i] for i in items)
    out=ROOT/'results/member4/eclat_standalone'; out.mkdir(parents=True,exist_ok=True)
    if found: write_csv(out/'eclat_itemsets.csv',[dict(support=c/n,itemsets=json.dumps(list(k)),item_count=len(k),descriptions=describe(k),support_count=c) for k,c in sorted(found.items(),key=lambda x:(-x[1],x[0]))])
    else: (out/'eclat_itemsets.csv').write_text('support,itemsets,item_count,descriptions,support_count\n')
    if rr: write_csv(out/'eclat_rules.csv',[dict(antecedents=json.dumps(list(a)),consequents=json.dumps(list(b)),antecedent_description=describe(a),consequent_description=describe(b),support=v[0],confidence=v[1],lift=v[2]) for (a,b),v in sorted(rr.items(),key=lambda x:(-x[1][2],-x[1][1],x[0]))])
    else: (out/'eclat_rules.csv').write_text('antecedents,consequents,antecedent_description,consequent_description,support,confidence,lift\n')
    (out/'settings.json').write_text(json.dumps(dict(min_support=support,min_confidence=confidence,transactions=n),indent=2))
    print(f'{n:,} encounters | {len(found):,} frequent itemsets | {len(rr):,} rules | support={support:.2%} confidence={confidence:.2%}')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--support',type=float,default=.05); p.add_argument('--confidence',type=float,default=.6); a=p.parse_args(); main(a.support,a.confidence)
