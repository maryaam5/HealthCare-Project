from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

RESULTS = ROOT / "results" / "member3"
PROCESSED = ROOT / "data" / "processed" / "member3"

FIGURES = RESULTS / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

thresholds = pd.read_csv(
    RESULTS / "threshold_comparison.csv"
)

patterns = pd.read_csv(
    RESULTS / "multi_item_patterns.csv"
)

transactions = pd.read_csv(
    PROCESSED / "transactions.csv"
)


def save_figure(filename):
    plt.tight_layout()
    plt.savefig(
        FIGURES / filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()


# Chart 1: Frequent itemsets vs support

itemsets = (
    thresholds
    .drop_duplicates("min_support")
    .sort_values("min_support", ascending=False)
)

plt.figure(figsize=(8, 5))

bars = plt.bar(
    itemsets["min_support"].map(lambda x: f"{x:.0%}"),
    itemsets["apriori_itemsets"],
    color="#3178A8"
)

plt.bar_label(bars, padding=3)
plt.xlabel("Minimum Support")
plt.ylabel("Number of Frequent Itemsets")
plt.title("Effect of Minimum Support on Frequent Itemsets")
plt.ylim(0, itemsets["apriori_itemsets"].max() * 1.15)

save_figure("frequent_itemsets_vs_support.png")


# Chart 2: Association rules vs confidence

plt.figure(figsize=(9, 5))

for support, group in thresholds.groupby("min_support"):

    group = group.sort_values("min_confidence")

    plt.plot(
        group["min_confidence"] * 100,
        group["apriori_rules"],
        marker="o",
        label=f"Support = {support:.0%}"
    )

plt.xlabel("Minimum Confidence (%)")
plt.ylabel("Number of Association Rules")
plt.title("Effect of Support and Confidence on Rules")
plt.xticks([50, 60, 70, 80])
plt.legend()
plt.grid(alpha=0.2)

save_figure("association_rules_vs_confidence.png")


# Chart 3: Top 10 multi-item patterns

top_patterns = (
    patterns
    .nlargest(10, "rule_count")
    .sort_values("rule_count")
)

plt.figure(figsize=(13, 7))

plt.barh(
    top_patterns["type_pattern"],
    top_patterns["rule_count"],
    color="#258C81"
)

plt.xlabel("Number of Rules")
plt.title("Top 10 Multi-Item Rule Patterns")

save_figure("top_multi_item_patterns.png")


# Chart 4: Transaction size distribution

sizes = (
    transactions["item_count"]
    .value_counts()
    .sort_index()
)

plt.figure(figsize=(10, 5))

plt.bar(
    sizes.index,
    sizes.values,
    color="#647DB5"
)

plt.xlabel("Number of Items per Encounter")
plt.ylabel("Number of Transactions")
plt.title("Transaction Size Distribution")

save_figure("transaction_size_distribution.png")


print("Visualizations completed successfully!")

for file in FIGURES.glob("*.png"):
    print(file.name)