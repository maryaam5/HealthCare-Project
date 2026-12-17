"""Render charts from measured CSVs."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def visualize(out):
    out=Path(out); figs=out/'figures'; figs.mkdir(exist_ok=True)
    def read(name):
        with (out/name).open() as f: return list(csv.DictReader(f))
    data=read('benchmark_summary.csv'); checks=read('threshold_comparison.csv')
    for metric,label,file in [('median_seconds','Median execution time (s)','execution_time'),('median_additional_peak_mib','Median additional peak RSS (MiB)','memory_consumption')]:
        fig,ax=plt.subplots(figsize=(8,4.6),layout='constrained')
        for a,name in [('apriori','Apriori'),('fpgrowth','FP-Growth'),('eclat','ECLAT')]:
            rows=[r for r in data if r['algorithm']==a]; ax.plot([100*float(r['min_support']) for r in rows],[float(r[metric]) for r in rows],marker='o',label=name)
        ax.set(xlabel='Minimum support (%)',ylabel=label,title=f'{label} — {out.name} backend',xticks=[1,2,5,10]); ax.invert_xaxis(); ax.grid(alpha=.25); ax.legend(); fig.savefig(figs/f'{file}.png',dpi=200); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.6),layout='constrained'); rows=[r for r in checks if float(r['min_confidence'])==.6]; ax.plot([100*float(r['min_support']) for r in rows],[int(r['eclat_itemsets']) for r in rows],marker='o',label='All three algorithms'); ax.set(xlabel='Minimum support (%)',ylabel='Frequent itemsets',title='Frequent itemsets — exact agreement',xticks=[1,2,5,10]); ax.invert_xaxis(); ax.grid(alpha=.25); ax.legend(); fig.savefig(figs/'itemset_counts.png',dpi=200); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.6),layout='constrained')
    for s in sorted({float(r['min_support']) for r in checks},reverse=True):
        rows=[r for r in checks if float(r['min_support'])==s]; ax.plot([100*float(r['min_confidence']) for r in rows],[int(r['eclat_rules']) for r in rows],marker='o',label=f'Support {s:.0%}')
    ax.set(xlabel='Minimum confidence (%)',ylabel='Association rules',title='Rule counts — all three algorithms agree',xticks=[50,60,70,80]); ax.grid(alpha=.25); ax.legend(); fig.savefig(figs/'rule_counts.png',dpi=200); plt.close(fig)
