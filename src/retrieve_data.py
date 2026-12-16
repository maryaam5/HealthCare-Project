import psycopg
import pandas as pd
import getpass


def retrieve_data():
    password = getpass.getpass("PostgreSQL password: ")

    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="healthcare_dwh",
        user="postgres",
        password=password
    ) as conn:

        conn.read_only = True

        query = """
            SELECT
                f.patient_key,
                f.encounter_key,
                i.item_key,
                i.item_type,
                i.code_system,
                i.code,
                i.description
            FROM fact_clinical_event f
            JOIN dim_clinical_item i
                ON f.item_key = i.item_key
        """

        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            columns = [col.name for col in cur.description]

    return pd.DataFrame(rows, columns=columns)


if __name__ == "__main__":
    df = retrieve_data()

    print("Data retrieved successfully!")
    print("Dataset shape:", df.shape)

    print("\nFirst 5 records:")
    print(df.head())

    print("\nClinical item types:")
    print(df["item_type"].value_counts())