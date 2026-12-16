
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

RESULTS = ROOT / "results" / "member3"
PROCESSED = ROOT / "data" / "processed" / "member3"

# Load existing rules and clinical item catalog
rules = pd.read_csv(
    RESULTS / "exploratory_rules.csv"
)

catalog = pd.read_csv(
    PROCESSED / "item_catalog.csv",
    dtype={"item_key": str}
)

item_types = catalog.set_index(
    "item_key"
)["item_type"].to_dict()

# Select multi-item rules
multi = rules[
    rules["rule_type"] == "MULTI_ITEM"
].copy()


def get_types(items):
    return {
        item_types[str(item)]
        for item in json.loads(items)
    }


antecedent_types = multi["antecedents"].apply(get_types)
consequent_types = multi["consequents"].apply(get_types)

# Classify rules according to clinical item types
multi["type_pattern"] = [
    " + ".join(sorted(a)) + " -> " + " + ".join(sorted(c))
    for a, c in zip(antecedent_types, consequent_types)
]

multi["contains_condition"] = [
    "CONDITION" in (a | c)
    for a, c in zip(antecedent_types, consequent_types)
]

multi["condition_to_medication"] = [
    "CONDITION" in a and "MEDICATION" in c
    for a, c in zip(antecedent_types, consequent_types)
]

multi["medication_to_condition"] = [
    "MEDICATION" in a and "CONDITION" in c
    for a, c in zip(antecedent_types, consequent_types)
]

# Count rules by category pattern
summary = (
    multi["type_pattern"]
    .value_counts()
    .rename_axis("type_pattern")
    .reset_index(name="rule_count")
)

# Select rules connecting conditions and medications
target = multi[
    multi["condition_to_medication"]
    | multi["medication_to_condition"]
].sort_values(
    ["lift", "confidence", "support"],
    ascending=False
)

# Save results
multi.to_csv(
    RESULTS / "multi_item_rules.csv",
    index=False
)

summary.to_csv(
    RESULTS / "multi_item_patterns.csv",
    index=False
)

target.to_csv(
    RESULTS / "condition_medication_multi_rules.csv",
    index=False
)

# Display results
print("Multi-item rules analysis completed!")

print("\nTotal multi-item rules:", len(multi))

print(
    "Rules involving conditions:",
    multi["contains_condition"].sum()
)

print(
    "Condition to medication:",
    multi["condition_to_medication"].sum()
)

print(
    "Medication to condition:",
    multi["medication_to_condition"].sum()
)

print("\nTop 10 category patterns:")
print(summary.head(10).to_string(index=False))

print("\nTop 5 positive condition-medication rules:")

columns = [
    "antecedents_description",
    "consequents_description",
    "support",
    "confidence",
    "lift"
]

positive_target = target[target["lift"] > 1]

if positive_target.empty:
    print("No matching positive rules at the current thresholds.")
else:
    print(
        positive_target[columns]
        .head(5)
        .to_string(index=False)
    )
