
import csv
from pathlib import Path
from datetime import datetime, date, timezone
import getpass
import psycopg

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

FILES = {
    "patients": "patients.csv",
    "encounters": "encounters.csv",
    "conditions": "conditions.csv",
    "medications": "medications.csv",
    "procedures": "procedures.csv",
}

CODE_SYSTEMS = {
    "conditions": "SNOMED-CT",
    "medications": "RxNorm",
    "procedures": "SNOMED-CT",
}


def read_csv(name):
    with open(RAW / FILES[name], encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_date(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00")).date()


def parse_datetime(value):
    if not value:
        return None
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def date_key(d):
    return int(d.strftime("%Y%m%d"))


def main():
    password = getpass.getpass("PostgreSQL password: ")

    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="healthcare_dwh",
        user="postgres",
        password=password,
    ) as conn:

        with conn.cursor() as cur:

            print("Loading patients...")
            patients = read_csv("patients")

            cur.executemany("""
                INSERT INTO dim_patient
                (patient_id, birth_date, death_date, gender, race, ethnicity)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (patient_id) DO UPDATE SET
                    birth_date = EXCLUDED.birth_date,
                    death_date = EXCLUDED.death_date,
                    gender = EXCLUDED.gender,
                    race = EXCLUDED.race,
                    ethnicity = EXCLUDED.ethnicity
            """, [
                (
                    r["Id"], parse_date(r["BIRTHDATE"]),
                    parse_date(r["DEATHDATE"]), r["GENDER"],
                    r["RACE"], r["ETHNICITY"]
                )
                for r in patients
            ])

            print("Loading encounters...")
            encounters = read_csv("encounters")

            cur.executemany("""
                INSERT INTO dim_encounter
                (encounter_id, encounter_class, start_time, end_time, description)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (encounter_id) DO UPDATE SET
                    encounter_class = EXCLUDED.encounter_class,
                    start_time = EXCLUDED.start_time,
                    end_time = EXCLUDED.end_time,
                    description = EXCLUDED.description
            """, [
                (
                    r["Id"], r["ENCOUNTERCLASS"],
                    parse_datetime(r["START"]),
                    parse_datetime(r["STOP"]), r["DESCRIPTION"]
                )
                for r in encounters
            ])

            print("Loading clinical items...")
            events = {
                name: read_csv(name)
                for name in ("conditions", "medications", "procedures")
            }

            for name, rows in events.items():
                cur.executemany("""
                    INSERT INTO dim_clinical_item
                    (item_type, code_system, code, description)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (item_type, code_system, code)
                    DO NOTHING
                """, [
                    (
                        name[:-1].upper() if name != "medications"
                        else "MEDICATION",
                        CODE_SYSTEMS[name], r["CODE"], r["DESCRIPTION"]
                    )
                    for r in rows
                ])

            print("Loading dates...")
            all_dates = set()

            for rows in events.values():
                for r in rows:
                    d = parse_date(r["START"])
                    if d:
                        all_dates.add(d)

            cur.executemany("""
                INSERT INTO dim_date (date_key, full_date)
                VALUES (%s, %s)
                ON CONFLICT (date_key) DO NOTHING
            """, [(date_key(d), d) for d in sorted(all_dates)])

            print("Preparing warehouse keys...")

            cur.execute("SELECT patient_id, patient_key FROM dim_patient")
            patient_keys = dict(cur.fetchall())

            cur.execute("SELECT encounter_id, encounter_key FROM dim_encounter")
            encounter_keys = dict(cur.fetchall())

            cur.execute("""
                SELECT item_type, code_system, code, item_key
                FROM dim_clinical_item
            """)
            item_keys = {
                (t, s, c): k for t, s, c, k in cur.fetchall()
            }

            cur.execute("SELECT date_key, date_key FROM dim_date")
            date_keys = dict(cur.fetchall())

            print("Loading fact table...")
            fact_rows = []

            for name, rows in events.items():
                item_type = {
                    "conditions": "CONDITION",
                    "medications": "MEDICATION",
                    "procedures": "PROCEDURE",
                }[name]

                for index, r in enumerate(rows, start=1):
                    d = parse_date(r["START"])

                    fact_rows.append((
                        patient_keys[r["PATIENT"]],
                        item_keys[(item_type, CODE_SYSTEMS[name], r["CODE"])],
                        date_keys[date_key(d)],
                        encounter_keys[r["ENCOUNTER"]],
                        1,
                        r.get("REASONCODE") or None,
                        r.get("REASONDESCRIPTION") or None,
                        FILES[name],
                        index,
                    ))

            cur.executemany("""
                INSERT INTO fact_clinical_event
                (
                    patient_key, item_key, date_key, encounter_key,
                    event_count, reason_code, reason_description,
                    source_file, source_row
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (source_file, source_row) DO NOTHING
            """, fact_rows)

            print("Validating warehouse...")
            for table in (
                "dim_patient", "dim_encounter",
                "dim_clinical_item", "dim_date",
                "fact_clinical_event"
            ):
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                print(f"{table}: {cur.fetchone()[0]:,} rows")

            cur.execute("""
                SELECT COUNT(*)
                FROM fact_clinical_event f
                LEFT JOIN dim_patient p ON f.patient_key = p.patient_key
                LEFT JOIN dim_clinical_item i ON f.item_key = i.item_key
                LEFT JOIN dim_date d ON f.date_key = d.date_key
                LEFT JOIN dim_encounter e ON f.encounter_key = e.encounter_key
                WHERE p.patient_key IS NULL
                   OR i.item_key IS NULL
                   OR d.date_key IS NULL
                   OR e.encounter_key IS NULL
            """)
            invalid = cur.fetchone()[0]

            print("Invalid foreign-key references:", invalid)

            if invalid:
                raise RuntimeError("Warehouse validation failed.")

            print("\nETL COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
