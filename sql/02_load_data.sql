-- =====================================================================
-- Load the cleaned CSV into mla_records (psql only)
-- Run from the PROJECT ROOT so the relative path works:
--   psql -d tn_mla -f sql/02_load_data.sql
-- (No psql? Use sql/load_to_postgres.py instead, or pgAdmin's Import/Export tool.)
-- =====================================================================

\copy mla_records FROM 'data/processed/mla_clean.csv' WITH (FORMAT csv, HEADER true)

-- Quick check: expect 234 records, 230 sitting seats, 229 sitting people
SELECT
    (SELECT COUNT(*) FROM mla_records) AS records,
    (SELECT COUNT(*) FROM v_seats)     AS sitting_seats,
    (SELECT COUNT(*) FROM v_people)    AS sitting_people;
