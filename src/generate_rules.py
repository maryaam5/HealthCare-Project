import pandas as pd
import numpy as np
import json
from pathlib import Path
from mlxtend.frequent_patterns import association_rules


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/processed/member3"
RESULTS_DIR = ROOT / "results/member3"

MIN_CONFIDENCE = 0.60


def generate_rules(itemsets, num_transactions, min_confidence=0.60):

    return association_rules(
        itemsets,
        num_itemsets=num_transactions,
        metric="confidence",
        min_threshold=min_confidence
    )


def process_algorithm(algorithm):

    # Load frequent itemsets
    itemsets = pd.read_csv(
        RESULTS_DIR / f"{algorithm}_itemsets.csv",
        float_precision="round_trip"
    )

    itemsets["itemsets"] = itemsets["itemsets"].apply(
        lambda items: frozenset(json.loads(items))
    )

    num_transactions = len(
        pd.read_csv(DATA_DIR / "transactions.csv")
    )

    rules = generate_rules(
        itemsets[["support", "itemsets"]],
        num_transactions,
        MIN_CONFIDENCE
    )

    # Load clinical descriptions
    catalog = pd.read_csv(
        DATA_DIR / "item_catalog.csv",
        dtype={"item_key": str}
    ).set_index("item_key")

    labels = (
        catalog["item_type"] + ": " + catalog["description"]
    ).to_dict()

    rules["antecedent_description"] = rules["antecedents"].apply(
        lambda items: " | ".join(
            labels[item] for item in sorted(items)
        )
    )

    rules["consequent_description"] = rules["consequents"].apply(
        lambda items: " | ".join(
            labels[item] for item in sorted(items)
        )
    )

    for column in ["antecedents", "consequents"]:
        rules[column] = rules[column].apply(
            lambda items: json.dumps(sorted(items))
        )

    rules = rules[[
        "antecedents",
        "consequents",
        "antecedent_description",
        "consequent_description",
        "support",
        "confidence",
        "lift"
    ]]

    rules = rules.sort_values(
        ["lift", "confidence", "support"],
        ascending=False
    )

    rules.to_csv(
        RESULTS_DIR / f"{algorithm}_rules.csv",
        index=False
    )

    print(f"\n{algorithm.upper()} RESULTS")
    print("Total association rules:", len(rules))
    print("Positive associations:", (rules["lift"] > 1).sum())

    print("\nTop 5 rules:")
    print(rules[[
        "antecedent_description",
        "consequent_description",
        "support",
        "confidence",
        "lift"
    ]].head(5).to_string(index=False))

    return rules


if __name__ == "__main__":

    a = process_algorithm("apriori")
    b = process_algorithm("fpgrowth")

    keys = ["antecedents", "consequents"]
    metrics = ["support", "confidence", "lift"]

    a = a.set_index(keys).sort_index()
    b = b.set_index(keys).sort_index()

    matched = a.index.equals(b.index) and np.allclose(
        a[metrics],
        b[metrics],
        rtol=0,
        atol=1e-10
    )

    print("\nAssociation rules match:", matched)