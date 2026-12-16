import pandas as pd
import json
from pathlib import Path

from encode_transactions import load_encoded_transactions
from fpgrowth_model import run_fpgrowth
from generate_rules import generate_rules


ROOT = Path(__file__).resolve().parent.parent

encoded_df = load_encoded_transactions()

itemsets = run_fpgrowth(
    encoded_df, min_support=0.01
)

rules = generate_rules(
    itemsets, len(encoded_df), min_confidence=0.60
)

catalog = pd.read_csv(
    ROOT / "data/processed/member3/item_catalog.csv",
    dtype={"item_key": str}
).set_index("item_key")

labels = catalog["description"].to_dict()
types = catalog["item_type"].to_dict()


def classify_rule(row):

    if len(row["antecedents"]) == 1 and len(row["consequents"]) == 1:

        a = next(iter(row["antecedents"]))
        b = next(iter(row["consequents"]))

        return f"{types[a]} -> {types[b]}"

    return "MULTI_ITEM"


rules["rule_type"] = rules.apply(classify_rule, axis=1)

for column in ["antecedents", "consequents"]:

    rules[column + "_description"] = rules[column].apply(
        lambda items: " | ".join(
            labels[item] for item in sorted(items)
        )
    )

    rules[column] = rules[column].apply(
        lambda items: json.dumps(sorted(items))
    )

rules = rules[[
    "antecedents",
    "consequents",
    "antecedents_description",
    "consequents_description",
    "rule_type",
    "support",
    "confidence",
    "lift"
]]

rules = rules.sort_values(
    ["lift", "confidence", "support"],
    ascending=False
)

top_rules = rules[
    (rules["rule_type"] != "MULTI_ITEM")
    & (rules["lift"] > 1)
].groupby("rule_type").head(5)

output_dir = ROOT / "results/member3"

rules.to_csv(
    output_dir / "exploratory_rules.csv",
    index=False
)

top_rules.to_csv(
    output_dir / "top_rules_by_type.csv",
    index=False
)

print("Total rules:", len(rules))

print("\nRules by category:")
print(rules["rule_type"].value_counts())

print("\nTop rules by category:")
print(top_rules[[
    "rule_type",
    "antecedents_description",
    "consequents_description",
    "support",
    "confidence",
    "lift"
]].to_string(index=False))