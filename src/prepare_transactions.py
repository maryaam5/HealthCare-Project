from retrieve_data import retrieve_data
from pathlib import Path
import json

df = retrieve_data()

# Group clinical items by encounter
transactions = (
    df.groupby("encounter_key")["item_key"]
    .apply(lambda items: sorted(set(map(int, items))))
    .reset_index(name="items")
)

transactions["item_count"] = transactions["items"].apply(len)

# Map item IDs to clinical descriptions
item_catalog = df[
    ["item_key", "item_type", "code_system", "code", "description"]
].drop_duplicates()

# Save results
output_dir = (
    Path(__file__).resolve().parent.parent
    / "data" / "processed" / "member3"
)

output_dir.mkdir(parents=True, exist_ok=True)

transactions["items"] = transactions["items"].apply(json.dumps)

transactions.to_csv(
    output_dir / "transactions.csv", index=False
)

item_catalog.to_csv(
    output_dir / "item_catalog.csv", index=False
)

print("Transaction preparation completed!")
print("Total clinical events:", len(df))
print("Total transactions:", len(transactions))
print("Unique clinical items:", len(item_catalog))

print("\nFirst 5 transactions:")
print(transactions.head())

print("\nTransaction size statistics:")
print(transactions["item_count"].describe())