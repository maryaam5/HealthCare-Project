import pandas as pd
import numpy as np
from pathlib import Path

from encode_transactions import load_encoded_transactions
from apriori_model import run_apriori
from fpgrowth_model import run_fpgrowth
from generate_rules import generate_rules


ROOT = Path(__file__).resolve().parent.parent

SUPPORTS = [0.10, 0.05, 0.02, 0.01]
CONFIDENCES = [0.50, 0.60, 0.70, 0.80]


def compare_itemsets(a, b):

    first = dict(zip(a["itemsets"], a["support"]))
    second = dict(zip(b["itemsets"], b["support"]))

    return first.keys() == second.keys() and all(
        np.isclose(first[key], second[key], rtol=0, atol=1e-12)
        for key in first
    )


def compare_rules(a, b):

    keys = ["antecedents", "consequents"]
    metrics = ["support", "confidence", "lift"]

    first = {
        tuple(row[:2]): row[2:]
        for row in a[keys + metrics].itertuples(
            index=False, name=None
        )
    }

    second = {
        tuple(row[:2]): row[2:]
        for row in b[keys + metrics].itertuples(
            index=False, name=None
        )
    }

    return first.keys() == second.keys() and all(
        np.allclose(first[key], second[key], rtol=0, atol=1e-10)
        for key in first
    )


encoded_df = load_encoded_transactions()

summary = []

for support in SUPPORTS:

    print(f"\nTesting support: {support:.0%}", flush=True)

    apriori_items = run_apriori(encoded_df, support)
    fpgrowth_items = run_fpgrowth(encoded_df, support)

    itemsets_match = compare_itemsets(
        apriori_items, fpgrowth_items
    )

    for confidence in CONFIDENCES:

        apriori_rules = generate_rules(
            apriori_items, len(encoded_df), confidence
        )

        fpgrowth_rules = generate_rules(
            fpgrowth_items, len(encoded_df), confidence
        )

        summary.append({
            "min_support": support,
            "min_confidence": confidence,
            "apriori_itemsets": len(apriori_items),
            "fpgrowth_itemsets": len(fpgrowth_items),
            "apriori_rules": len(apriori_rules),
            "fpgrowth_rules": len(fpgrowth_rules),
            "itemsets_match": itemsets_match,
            "rules_match": compare_rules(
                apriori_rules, fpgrowth_rules
            )
        })


results = pd.DataFrame(summary)

output_dir = ROOT / "results/member3"

output_dir.mkdir(parents=True, exist_ok=True)

results.to_csv(
    output_dir / "threshold_comparison.csv",
    index=False
)

print("\nThreshold experiments completed!")
print(results.to_string(index=False))