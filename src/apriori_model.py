import pandas as pd
import json
from pathlib import Path
from mlxtend.frequent_patterns import apriori
from encode_transactions import load_encoded_transactions


ROOT = Path(__file__).resolve().parent.parent


def run_apriori(encoded_df, min_support=0.05):

    return apriori(
        encoded_df,
        min_support=min_support,
        use_colnames=True,
        low_memory=True
    )


if __name__ == "__main__":

    encoded_df = load_encoded_transactions()

    frequent_itemsets = run_apriori(encoded_df)

    # Load clinical item descriptions
    catalog = pd.read_csv(
        ROOT / "data/processed/member3/item_catalog.csv",
        dtype={"item_key": str}
    ).set_index("item_key")

    labels = (
        catalog["item_type"] + ": " + catalog["description"]
    ).to_dict()

    results = frequent_itemsets.copy()

    results["item_count"] = results["itemsets"].apply(len)

    results["descriptions"] = results["itemsets"].apply(
        lambda items: " | ".join(
            labels[item] for item in sorted(items)
        )
    )

    results["itemsets"] = results["itemsets"].apply(
        lambda items: json.dumps(sorted(items))
    )

    results = results.sort_values(
        "support", ascending=False
    )

    # Save results
    output_dir = ROOT / "results" / "member3"
    output_dir.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        output_dir / "apriori_itemsets.csv",
        index=False
    )

    print("Apriori completed successfully!")
    print("Minimum support: 0.05")
    print("Total frequent itemsets:", len(results))

    print("\nItemset size distribution:")
    print(results["item_count"].value_counts().sort_index())

    print("\nTop 10 frequent combinations:")
    print(
        results[results["item_count"] >= 2][
            ["descriptions", "support"]
        ].head(10).to_string(index=False)
    )