-- 1. Check warehouse row counts
SELECT 'dim_patient' AS table_name, COUNT(*) AS total_rows FROM dim_patient
UNION ALL
SELECT 'dim_encounter', COUNT(*) FROM dim_encounter
UNION ALL
SELECT 'dim_clinical_item', COUNT(*) FROM dim_clinical_item
UNION ALL
SELECT 'dim_date', COUNT(*) FROM dim_date
UNION ALL
SELECT 'fact_clinical_event', COUNT(*) FROM fact_clinical_event;

-- 2. Check duplicate clinical events
SELECT source_file, source_row, COUNT(*)
FROM fact_clinical_event
GROUP BY source_file, source_row
HAVING COUNT(*) > 1;

-- 3. Check missing required values
SELECT COUNT(*) AS invalid_events
FROM fact_clinical_event
WHERE patient_key IS NULL
   OR item_key IS NULL
   OR date_key IS NULL
   OR encounter_key IS NULL;

-- 4. Check clinical event types
SELECT i.item_type, COUNT(*) AS event_count
FROM fact_clinical_event f
JOIN dim_clinical_item i ON f.item_key = i.item_key
GROUP BY i.item_type
ORDER BY i.item_type;

-- 5. Check date range
SELECT MIN(full_date) AS earliest_date,
       MAX(full_date) AS latest_date
FROM dim_date;
