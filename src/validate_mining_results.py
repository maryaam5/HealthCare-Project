import json
import math
from pathlib import Path
from functools import lru_cache
from collections import defaultdict

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

PROCESSED = ROOT / "data" / "processed" / "member3"
RESULTS = ROOT / "results" / "member3"

transactions_df = pd.read_csv(
    PROCESSED / "transactions.csv"
)

transactions = [
    set(map(str, json.loads(items)))
    for items in transactions_df["items"]
]

N = len(transactions)

# Map each item to the transactions containing it
item_transactions = defaultdict(set)

for transaction_id, transaction in enumerate(transactions):
    for item in transaction:
        item_transactions[item].add(transaction_id)


# Independently count occurrences of an itemset
@lru_cache(maxsize=None)
def count_itemset(items):
    transaction_sets = [
        item_transactions[item]
        for item in items
    ]

    return len(set.intersection(*transaction_sets))


files = [
    "apriori_rules.csv",
    "fpgrowth_rules.csv",
    "exploratory_rules.csv"
]

validation_results = []

print("Total transactions:", N)

for filename in files:

    rules = pd.read_csv(RESULTS / filename)

    passed_count = 0

    for _, rule in rules.iterrows():

        A = frozenset(
            map(str, json.loads(rule["antecedents"]))
        )

        B = frozenset(
            map(str, json.loads(rule["consequents"]))
        )

        count_A = count_itemset(A)
        count_B = count_itemset(B)
        count_AB = count_itemset(A | B)

        # Calculate metrics independently
        support = count_AB / N
        confidence = count_AB / count_A
        lift = confidence / (count_B / N)

        support_match = math.isclose(
            support, rule["support"],
            rel_tol=1e-8, abs_tol=1e-6
        )

        confidence_match = math.isclose(
            confidence, rule["confidence"],
            rel_tol=1e-8, abs_tol=1e-6
        )

        lift_match = math.isclose(
            lift, rule["lift"],
            rel_tol=1e-8, abs_tol=1e-6
        )

        passed = (
            support_match
            and confidence_match
            and lift_match
        )

        passed_count += int(passed)

        validation_results.append({
            "source": filename,
            "antecedents": rule["antecedents"],
            "consequents": rule["consequents"],
            "count_A": count_A,
            "count_B": count_B,
            "count_AB": count_AB,
            "calculated_support": support,
            "calculated_confidence": confidence,
            "calculated_lift": lift,
            "support_match": support_match,
            "confidence_match": confidence_match,
            "lift_match": lift_match,
            "validation_passed": passed
        })

    print("\nFile:", filename)
    print("Total rules:", len(rules))
    print("Passed:", passed_count)
    print("Failed:", len(rules) - passed_count)

validation_df = pd.DataFrame(validation_results)

validation_df.to_csv(
    RESULTS / "rules_validation.csv",
    index=False
)

print("\nTotal rule records validated:", len(validation_df))
print(
    "All calculations correct:",
    validation_df["validation_passed"].all()
)