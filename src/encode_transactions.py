import pandas as pd
import json
from pathlib import Path
from mlxtend.preprocessing import TransactionEncoder


def load_encoded_transactions():

    data_path = (
        Path(__file__).resolve().parent.parent
        / "data" / "processed" / "member3"
        / "transactions.csv"
    )

    df = pd.read_csv(data_path)

    transactions = [
        [str(item) for item in json.loads(items)]
        for items in df["items"]
    ]

    encoder = TransactionEncoder()

    encoded_array = encoder.fit(transactions).transform(
        transactions, sparse=True
    )

    encoded_df = pd.DataFrame.sparse.from_spmatrix(
        encoded_array,
        index=df["encounter_key"],
        columns=encoder.columns_
    )

    return encoded_df


if __name__ == "__main__":

    encoded_df = load_encoded_transactions()

    print("One-Hot Encoding completed!")
    print("Matrix shape:", encoded_df.shape)

    print("\nFirst 5 transactions:")
    print(encoded_df.iloc[:5, :10])

    print("\nMatrix density:", encoded_df.sparse.density)