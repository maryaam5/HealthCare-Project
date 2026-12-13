
BEGIN;

-- 1. Patient Dimension
CREATE TABLE dim_patient (
    patient_key INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    patient_id VARCHAR(50) NOT NULL UNIQUE,
    birth_date DATE,
    death_date DATE,
    gender VARCHAR(20),
    race VARCHAR(100),
    ethnicity VARCHAR(100)
);

-- 2. Clinical Item Dimension
CREATE TABLE dim_clinical_item (
    item_key INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    item_type VARCHAR(20) NOT NULL,
    code_system VARCHAR(100) NOT NULL,
    code VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,

    CHECK (item_type IN (
        'CONDITION',
        'MEDICATION',
        'PROCEDURE'
    )),

    UNIQUE (item_type, code_system, code)
);

-- 3. Date Dimension
CREATE TABLE dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,

    day INT GENERATED ALWAYS AS
        (EXTRACT(DAY FROM full_date)::INT) STORED,

    month INT GENERATED ALWAYS AS
        (EXTRACT(MONTH FROM full_date)::INT) STORED,

    year INT GENERATED ALWAYS AS
        (EXTRACT(YEAR FROM full_date)::INT) STORED,

    CHECK (
        date_key =
            EXTRACT(YEAR FROM full_date)::INT * 10000 +
            EXTRACT(MONTH FROM full_date)::INT * 100 +
            EXTRACT(DAY FROM full_date)::INT
    )
);

-- 4. Encounter Dimension
CREATE TABLE dim_encounter (
    encounter_key INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    encounter_id VARCHAR(50) NOT NULL UNIQUE,
    encounter_class VARCHAR(100),
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    description TEXT
);

-- 5. Clinical Event Fact Table
CREATE TABLE fact_clinical_event (
    event_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    patient_key INT NOT NULL,
    item_key INT NOT NULL,
    date_key INT NOT NULL,
    encounter_key INT NOT NULL,

    event_count INT NOT NULL DEFAULT 1,
    reason_code VARCHAR(100),
    reason_description TEXT,

    source_file VARCHAR(50) NOT NULL,
    source_row INT NOT NULL,

    FOREIGN KEY (patient_key)
        REFERENCES dim_patient(patient_key),

    FOREIGN KEY (item_key)
        REFERENCES dim_clinical_item(item_key),

    FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key),

    FOREIGN KEY (encounter_key)
        REFERENCES dim_encounter(encounter_key),

    CHECK (event_count = 1),
    CHECK (source_row > 0),

    UNIQUE (source_file, source_row)
);

-- Indexes
CREATE INDEX idx_fact_patient
ON fact_clinical_event(patient_key);

CREATE INDEX idx_fact_item
ON fact_clinical_event(item_key);

CREATE INDEX idx_fact_date
ON fact_clinical_event(date_key);

CREATE INDEX idx_fact_encounter
ON fact_clinical_event(encounter_key);

COMMIT;
