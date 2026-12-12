# Tamil Nadu MLA Affidavit Analysis

**End-to-end data analytics | PostgreSQL | Statistical inference | K-Means | Streamlit**

An analytical exploration of declared wealth, education, occupation, age and criminal-case counts in the Tamil Nadu Assembly Election 2026 affidavit dataset. The project combines reproducible data preparation, exploratory analysis, SQL reporting, statistical testing, unsupervised learning and an interactive dashboard.

**Live dashboard:** Coming soon (Streamlit Community Cloud).

## Key findings

- **Wealth is highly skewed:** median net worth is ₹3.23 crore versus a mean of ₹40.09 crore. Removing the three largest asset records reduces the mean to ₹11.45 crore, while the median remains ₹3.21 crore.
- **Declared-case status and wealth:** 118 of 229 sitting MLAs (51.5%) declare at least one case. Median net worth is ₹3.97 crore for those with declared cases and ₹2.57 crore for those without (Mann–Whitney U, p = 0.018; small effect).
- **Age and wealth:** Spearman rho = +0.34 (p < 0.001), indicating a moderate positive association in this dataset.

## Dataset and data quality

Source as documented in the notebooks: self-sworn affidavits of winning candidates, Election Commission of India, compiled by ADR / MyNeta ([MyNeta](https://www.myneta.info/)).

| Analysis population | Records |
|---|---:|
| Original constituency records | 234 |
| Sitting seats | 230 |
| Unique sitting MLAs | 229 |

Four resigned records and one repeat person record are excluded from person-level analysis but retained in the cleaned dataset. District SQL comparisons use seat-level data.

## Workflow

1. **Audit and cleaning:** inspect missing values, duplicates and numeric fields; standardize text labels; distinguish seat and person IDs; flag unusual financial records.
2. **Feature engineering:** calculate net worth, crore-denominated financial values, age groups, education levels, occupation groups and case bands.
3. **EDA:** compare wealth, declared cases and demographics using medians, log/symmetric-log plots and group-size checks.
4. **PostgreSQL:** use aggregations, filtered counts, percentile functions, CTEs and window functions to answer ten numbered analytical questions (including two parts for Q4).
5. **Statistical analysis:** permutation chi-square tests, Mann–Whitney U, Kruskal–Wallis, Spearman correlations, effect sizes, bootstrap confidence intervals and robustness checks.
6. **Machine learning:** transform and standardize numeric features, evaluate K-Means and describe cluster profiles.
7. **Dashboard:** present interactive charts, filters, individual profiles and downloadable results.

## Statistical results

| Comparison | Test | p-value | Effect size |
|---|---|---:|---|
| Party vs declared-case status | Permutation chi-square | 0.001 | Cramér's V = 0.26 |
| Education vs declared-case status | Permutation chi-square | 0.053 | V = 0.22 |
| Occupation vs declared-case status | Permutation chi-square | <0.001 | V = 0.34 |
| Net worth by declared-case status | Mann–Whitney U | 0.018 | Rank-biserial r = 0.18 |
| Net worth across parties | Kruskal–Wallis | 0.002 | Epsilon-squared = 0.059 |
| Age vs net worth | Spearman | <0.001 | rho = 0.34 |
| Net worth vs case count | Spearman | 0.014 | rho = 0.16 |

Education did not show clear evidence of association at the 5% threshold. Party tests include 214 MLAs from parties with at least five records. Holm adjustment is applied to pairwise follow-ups, not across the seven main tests; borderline findings are exploratory.

## K-Means clustering

Features: age, signed-log net worth and log(1 + declared cases), standardized before fitting. Party, district, education and occupation are excluded from clustering features.

Evaluated k = 2–8 using inertia, silhouette, stability across random seeds and minimum cluster share. Selected k = 4 under the notebook's eligibility rule, with silhouette = 0.306 and stability ARI = 0.826. Removing the three largest asset records gives agreement ARI = 0.78.

| Cluster | Descriptive profile | MLAs | Median age | Median net worth (₹ Cr) |
|---|---|---:|---:|---:|
| 1 | Younger, lower net worth | 75 | 39 | 0.79 |
| 2 | Older, fewer declared cases | 58 | 62 | 3.27 |
| 3 | More declared cases | 60 | 56 | 3.97 |
| 4 | Higher net worth | 36 | 53.5 | 25.35 |

The silhouette score indicates modest separation. These are exploratory segments, not natural categories or predictions about individuals.

## Interactive dashboard

- Overview: headline metrics and distributions
- Compare groups: party, district, education, occupation and age comparisons
- Profiles: cluster summaries and interactive scatter plots
- MLA table: search, individual profiles and CSV export
- About: data source, methodology and limitations

## Project structure

```text
tn-mla-analysis/
├── .streamlit/config.toml
├── app/app.py
├── data/
│   ├── raw/candidates.xlsx
│   └── processed/
│       ├── mla_clean.csv
│       ├── mla_people.csv
│       ├── mla_seats.csv
│       └── mla_clusters.csv
├── images/
├── sql/
│   ├── 01_schema.sql
│   ├── 02_load_data.sql
│   ├── 03_queries.sql
│   └── results.md
├── tn_mla_analysis.ipynb
├── tn_mla_statistical_tests.ipynb
├── tn_mla_clustering.ipynb
├── requirements.txt
├── .gitignore
└── README.md
```

## Run locally

From the project root, install dependencies and launch the dashboard:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app/app.py
```

The dashboard reads `data/processed/mla_people.csv` and optionally `mla_clusters.csv`; no live PostgreSQL connection is required. To regenerate the data, run the analysis notebook followed by the statistical and clustering notebooks from the project root. The raw workbook is needed for regeneration.

SQL queries and saved results are in `sql/`. Database reproduction requires the complete table and view definitions in `01_schema.sql` before running the load and query scripts.

## Limitations

- Declared criminal cases are not convictions or proof of guilt.
- Affidavit figures are self-reported; 18 flagged records remain unverified in the saved analysis.
- Small groups and extreme wealth values require caution.
- Statistical associations do not establish causation; multiple main tests are exploratory.
- The analysis reflects the supplied dataset snapshot, not a continuously updated register.

## Technologies

Python · Pandas · NumPy · Matplotlib · PostgreSQL 16 · SciPy · Scikit-learn · Altair · Streamlit · Jupyter

## Author

Sandhiya
