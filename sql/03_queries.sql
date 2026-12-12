-- =====================================================================
-- Tamil Nadu MLA Affidavit Analysis | PostgreSQL queries
-- Run after 01_schema.sql and 02_load_data.sql:
--   psql -d tn_mla -f sql/03_queries.sql
--
-- v_people : one row per sitting person (229 rows)  -> most questions
-- v_seats  : one row per sitting seat   (230 rows)  -> district questions
-- Money is in rupees crore (1 crore = 10,000,000). Criminal cases are DECLARED
-- cases, not convictions. Medians are used because wealth is highly skewed.
-- =====================================================================


-- ---------------------------------------------------------------------
-- Q1. Dataset overview
-- Question: How big is the dataset, and what are the headline numbers?
-- ---------------------------------------------------------------------
SELECT
    (SELECT COUNT(*) FROM mla_records)                                              AS total_records,
    (SELECT COUNT(*) FROM v_seats)                                                  AS sitting_seats,
    COUNT(*)                                                                        AS sitting_people,
    ROUND(100.0 * COUNT(*) FILTER (WHERE criminal_cases > 0) / COUNT(*), 1)         AS pct_with_declared_cases,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr,
    ROUND(AVG(net_worth_cr)::numeric, 2)                                            AS mean_net_worth_cr
FROM v_people;


-- ---------------------------------------------------------------------
-- Q2. Party scorecard
-- Question: How do the larger parties compare on wealth and declared cases?
-- Note: only parties with at least 5 MLAs, because tiny groups are unreliable.
-- ---------------------------------------------------------------------
SELECT
    party,
    COUNT(*)                                                                        AS mlas,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr,
    ROUND(100.0 * COUNT(*) FILTER (WHERE criminal_cases > 0) / COUNT(*), 1)         AS pct_with_declared_cases,
    ROUND(AVG(criminal_cases), 2)                                                   AS avg_declared_cases
FROM v_people
GROUP BY party
HAVING COUNT(*) >= 5
ORDER BY mlas DESC;


-- ---------------------------------------------------------------------
-- Q3. Top 10 by net worth
-- Question: Which MLAs declare the highest net worth, and are those values verified?
-- ---------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY net_worth DESC)   AS rank,
    candidate_name,
    party,
    constituency,
    ROUND(net_worth_cr::numeric, 2)         AS net_worth_cr,
    verified_against_affidavit
FROM v_people
ORDER BY net_worth DESC
LIMIT 10;


-- ---------------------------------------------------------------------
-- Q4a. Wealth by declared-case status
-- Question: Do MLAs who declare cases have a different net worth from those who do not?
-- ---------------------------------------------------------------------
SELECT
    has_criminal_case                                                               AS declared_a_case,
    COUNT(*)                                                                        AS mlas,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr,
    ROUND(AVG(net_worth_cr)::numeric, 2)                                            AS mean_net_worth_cr
FROM v_people
GROUP BY has_criminal_case
ORDER BY has_criminal_case DESC;


-- ---------------------------------------------------------------------
-- Q4b. Wealth by number of declared cases
-- Question: Does net worth change as the number of declared cases grows?
-- ---------------------------------------------------------------------
SELECT
    case_band                                                                       AS declared_cases,
    COUNT(*)                                                                        AS mlas,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr
FROM v_people
GROUP BY case_band
ORDER BY array_position(ARRAY['0', '1', '2-5', '6-10', '11+'], case_band);


-- ---------------------------------------------------------------------
-- Q5. District ranking
-- Question: Which districts have the highest median net worth, and how many
--           of their MLAs declare cases?
-- Note: seat-level view; only districts with at least 5 seats.
-- ---------------------------------------------------------------------
WITH district_stats AS (
    SELECT
        district,
        COUNT(*)                                                                       AS seats,
        ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2) AS median_net_worth_cr,
        ROUND(100.0 * COUNT(*) FILTER (WHERE criminal_cases > 0) / COUNT(*), 0)        AS pct_with_declared_cases
    FROM v_seats
    GROUP BY district
    HAVING COUNT(*) >= 5
)
SELECT
    RANK() OVER (ORDER BY median_net_worth_cr DESC) AS wealth_rank,
    district,
    seats,
    median_net_worth_cr,
    pct_with_declared_cases
FROM district_stats
ORDER BY wealth_rank;


-- ---------------------------------------------------------------------
-- Q6. Education level
-- Question: How do wealth and declared cases vary with education?
-- ---------------------------------------------------------------------
SELECT
    education_level,
    COUNT(*)                                                                        AS mlas,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr,
    ROUND(100.0 * COUNT(*) FILTER (WHERE criminal_cases > 0) / COUNT(*), 1)         AS pct_with_declared_cases
FROM v_people
GROUP BY education_level
ORDER BY array_position(
    ARRAY['Up to 8th', 'SSLC/HSLC/PUC', 'Diploma/ITI', 'Graduate', 'Post Graduate', 'Doctorate'],
    education_level);


-- ---------------------------------------------------------------------
-- Q7. Occupation group
-- Question: Which declared occupations are most common, and how do they compare?
-- ---------------------------------------------------------------------
SELECT
    occupation_group,
    COUNT(*)                                                                        AS mlas,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr,
    ROUND(100.0 * COUNT(*) FILTER (WHERE criminal_cases > 0) / COUNT(*), 1)         AS pct_with_declared_cases
FROM v_people
GROUP BY occupation_group
ORDER BY mlas DESC;


-- ---------------------------------------------------------------------
-- Q8. Age group
-- Question: How do younger and older MLAs differ?
-- ---------------------------------------------------------------------
SELECT
    age_group,
    COUNT(*)                                                                        AS mlas,
    ROUND(AVG(age), 1)                                                              AS avg_age,
    ROUND((percentile_cont(0.5) WITHIN GROUP (ORDER BY net_worth_cr))::numeric, 2)  AS median_net_worth_cr,
    ROUND(100.0 * COUNT(*) FILTER (WHERE criminal_cases > 0) / COUNT(*), 1)         AS pct_with_declared_cases
FROM v_people
GROUP BY age_group
ORDER BY array_position(ARRAY['Under 40', '40-55', 'Above 55'], age_group);


-- ---------------------------------------------------------------------
-- Q9. Three highest net worths in each party (window function)
-- Question: Who are the wealthiest MLAs inside each larger party?
-- ---------------------------------------------------------------------
WITH ranked AS (
    SELECT
        party,
        candidate_name,
        constituency,
        net_worth_cr,
        ROW_NUMBER() OVER (PARTITION BY party ORDER BY net_worth DESC) AS rank_in_party,
        COUNT(*)     OVER (PARTITION BY party)                         AS party_size
    FROM v_people
)
SELECT
    party,
    rank_in_party,
    candidate_name,
    constituency,
    ROUND(net_worth_cr::numeric, 2) AS net_worth_cr
FROM ranked
WHERE rank_in_party <= 3
  AND party_size >= 5
ORDER BY party, rank_in_party;


-- ---------------------------------------------------------------------
-- Q10. Highest debt relative to assets
-- Question: Which MLAs carry liabilities that are large compared with their assets?
-- ---------------------------------------------------------------------
SELECT
    candidate_name,
    party,
    constituency,
    ROUND(assets_cr::numeric, 2)                         AS assets_cr,
    ROUND(liabilities_cr::numeric, 2)                    AS liabilities_cr,
    ROUND(100.0 * liabilities / assets, 0)               AS liabilities_pct_of_assets
FROM v_people
WHERE assets > 0
ORDER BY liabilities::numeric / assets DESC
LIMIT 10;
