# SQL analysis results

Queries: [`03_queries.sql`](03_queries.sql) &nbsp;|&nbsp; Database: PostgreSQL 16 &nbsp;|&nbsp; Data: `data/processed/mla_clean.csv`

- `v_people` = 229 sitting people (one row per person); `v_seats` = 230 sitting seats (used for districts).
- Money is in ₹ crore. Medians are used because wealth is highly skewed.
- Criminal cases are **declared** cases, not convictions. Groups with few MLAs should be read with care.

## Q1. Dataset overview

**Question:** How big is the dataset, and what are the headline numbers?

|   total_records |   sitting_seats |   sitting_people |   pct_with_declared_cases |   median_net_worth_cr |   mean_net_worth_cr |
|----------------:|----------------:|-----------------:|--------------------------:|----------------------:|--------------------:|
|             234 |             230 |              229 |                      51.5 |                  3.23 |               40.09 |

## Q2. Party scorecard

**Question:** How do the larger parties compare on wealth and declared cases?  
**Note:** only parties with at least 5 MLAs, because tiny groups are unreliable.

| party   |   mlas |   median_net_worth_cr |   pct_with_declared_cases |   avg_declared_cases |
|:--------|-------:|----------------------:|--------------------------:|---------------------:|
| TVK     |    107 |                  2.28 |                      36.4 |                 0.76 |
| DMK     |     59 |                  4.44 |                      61   |                 1.78 |
| ADMK    |     43 |                  4.83 |                      65.1 |                 2.26 |
| INC     |      5 |                  4.1  |                      60   |                 4.6  |

## Q3. Top 10 by net worth

**Question:** Which MLAs declare the highest net worth, and are those values verified?

|   rank | candidate_name     | party   | constituency   |   net_worth_cr | verified_against_affidavit   |
|-------:|:-------------------|:--------|:---------------|---------------:|:-----------------------------|
|      1 | Leemarose Martin   | ADMK    | Lalgudi        |        5446.35 | Not checked                  |
|      2 | Joseph Vijay C     | TVK     | Perambur       |         641.22 | Not checked                  |
|      3 | Aadhav Arjuna      | TVK     | Villivakkam    |         504.85 | Not checked                  |
|      4 | Esakki Subaya      | ADMK    | Ambasamudram   |         413.36 | Not checked                  |
|      5 | Nithyanandhan K    | DMK     | Pollachi       |         143.54 | Not checked                  |
|      6 | Kumar R            | TVK     | Velachery      |         116.22 | Not checked                  |
|      7 | Balakrishnareddy P | ADMK    | Hosur          |          96.08 | Not checked                  |
|      8 | Nataraj NSN        | ADMK    | Kangayam       |          85.64 | Not checked                  |
|      9 | Ravimanoharan K    | ADMK    | Palani         |          83.6  | Not checked                  |
|     10 | Kathiravan S       | DMK     | Manachanallur  |          77.13 | Not checked                  |

## Q4a. Wealth by declared-case status

**Question:** Do MLAs who declare cases have a different net worth from those who do not?

| declared_a_case   |   mlas |   median_net_worth_cr |   mean_net_worth_cr |
|:------------------|-------:|----------------------:|--------------------:|
| Yes               |    118 |                  3.97 |               68.62 |
| No                |    111 |                  2.57 |                9.76 |

## Q4b. Wealth by number of declared cases

**Question:** Does net worth change as the number of declared cases grows?

| declared_cases   |   mlas |   median_net_worth_cr |
|:-----------------|-------:|----------------------:|
| 0                |    111 |                  2.57 |
| 1                |     43 |                  3.99 |
| 2-5              |     63 |                  3.95 |
| 6-10             |      7 |                 24.45 |
| 11+              |      5 |                  3.97 |

## Q5. District ranking

**Question:** Which districts have the highest median net worth, and how many of their MLAs declare cases?  
**Note:** seat-level view; only districts with at least 5 seats.

|   wealth_rank | district         |   seats |   median_net_worth_cr |   pct_with_declared_cases |
|--------------:|:-----------------|--------:|----------------------:|--------------------------:|
|             1 | Dindigul         |       7 |                 16.09 |                        71 |
|             2 | Tirunelveli      |       5 |                 11.01 |                        40 |
|             3 | Pudukkottai      |       5 |                  9.03 |                        40 |
|             4 | Tiruvannamalai   |       8 |                  9    |                        50 |
|             5 | Erode            |       7 |                  8.64 |                        43 |
|             6 | Salem            |      11 |                  8.07 |                        82 |
|             7 | Thiruchirappalli |       9 |                  6.32 |                        67 |
|             8 | Dharmapuri       |       5 |                  4.98 |                        40 |
|             9 | Cuddalore        |       9 |                  4.44 |                        78 |
|            10 | Namakkal         |       6 |                  4.02 |                         0 |
|            11 | Coimbatore       |      10 |                  3.9  |                        50 |
|            12 | Chennai          |      16 |                  3.78 |                        44 |
|            13 | Kanniyakumari    |       6 |                  3.43 |                        83 |
|            14 | Krishnagiri      |       6 |                  3.41 |                        50 |
|            15 | Tiruppur         |       8 |                  2.8  |                        38 |
|            16 | Viluppuram       |       7 |                  2.78 |                        86 |
|            17 | Thoothukudi      |       6 |                  2.6  |                        67 |
|            18 | Madurai          |      10 |                  2.59 |                        60 |
|            19 | Thiruvallur      |      10 |                  2.49 |                        20 |
|            19 | Tenkasi          |       5 |                  2.49 |                        60 |
|            21 | Virudhunagar     |       7 |                  2.35 |                        43 |
|            22 | Vellore          |       5 |                  2.33 |                        40 |
|            23 | Thanjavur        |       8 |                  1.96 |                        88 |
|            24 | Chengalpattu     |       6 |                  0.63 |                        33 |

## Q6. Education level

**Question:** How do wealth and declared cases vary with education?

| education_level   |   mlas |   median_net_worth_cr |   pct_with_declared_cases |
|:------------------|-------:|----------------------:|--------------------------:|
| Up to 8th         |     25 |                  3.03 |                      72   |
| SSLC/HSLC/PUC     |     60 |                  3.27 |                      50   |
| Diploma/ITI       |      4 |                  3.07 |                      75   |
| Graduate          |     83 |                  3.95 |                      50.6 |
| Post Graduate     |     44 |                  2.43 |                      36.4 |
| Doctorate         |     13 |                  6.27 |                      69.2 |

## Q7. Occupation group

**Question:** Which declared occupations are most common, and how do they compare?

| occupation_group   |   mlas |   median_net_worth_cr |   pct_with_declared_cases |
|:-------------------|-------:|----------------------:|--------------------------:|
| Agriculture        |     63 |                  4.44 |                      66.7 |
| Business           |     58 |                  3.97 |                      53.4 |
| Self Employed      |     26 |                  1.98 |                      26.9 |
| Lawyer/Advocate    |     19 |                  4.63 |                      47.4 |
| Other              |     14 |                  1.34 |                      35.7 |
| Politician         |     13 |                  4.58 |                      53.8 |
| Doctor             |     13 |                  2.56 |                      15.4 |
| Social Service     |     13 |                  1.98 |                      84.6 |
| Real Estate        |     10 |                  5.99 |                      40   |

## Q8. Age group

**Question:** How do younger and older MLAs differ?

| age_group   |   mlas |   avg_age |   median_net_worth_cr |   pct_with_declared_cases |
|:------------|-------:|----------:|----------------------:|--------------------------:|
| Under 40    |     43 |      34.5 |                  0.73 |                      25.6 |
| 40-55       |     92 |      47.9 |                  3.66 |                      55.4 |
| Above 55    |     94 |      64   |                  4.71 |                      59.6 |

## Q9. Three highest net worths in each party (window function)

**Question:** Who are the wealthiest MLAs inside each larger party?

| party   |   rank_in_party | candidate_name            | constituency   |   net_worth_cr |
|:--------|----------------:|:--------------------------|:---------------|---------------:|
| ADMK    |               1 | Leemarose Martin          | Lalgudi        |        5446.35 |
| ADMK    |               2 | Esakki Subaya             | Ambasamudram   |         413.36 |
| ADMK    |               3 | Balakrishnareddy P        | Hosur          |          96.08 |
| DMK     |               1 | Nithyanandhan K           | Pollachi       |         143.54 |
| DMK     |               2 | Kathiravan S              | Manachanallur  |          77.13 |
| DMK     |               3 | Periasamy I               | Athoor         |          73.43 |
| INC     |               1 | Praveen T T               | Vilavancode    |          65.68 |
| INC     |               2 | Jamal Mohamed Younoos Y N | Mayiladuthurai |           8.52 |
| INC     |               3 | Tharahai Cuthbert         | Colachal       |           4.1  |
| TVK     |               1 | Joseph Vijay C            | Perambur       |         641.22 |
| TVK     |               2 | Aadhav Arjuna             | Villivakkam    |         504.85 |
| TVK     |               3 | Kumar R                   | Velachery      |         116.22 |

## Q10. Highest debt relative to assets

**Question:** Which MLAs carry liabilities that are large compared with their assets?

| candidate_name      | party   | constituency   |   assets_cr |   liabilities_cr |   liabilities_pct_of_assets |
|:--------------------|:--------|:---------------|------------:|-----------------:|----------------------------:|
| Rajasekar E         | ADMK    | Cheyyur        |        0.69 |            24.06 |                        3505 |
| Sathish Christopher | TVK     | Radhapuram     |        1.47 |             3.37 |                         230 |
| Elangovan D         | TVK     | Manamadurai    |        0.12 |             0.18 |                         150 |
| Velumani S P        | ADMK    | Thondamuthur   |       13.11 |            19.2  |                         147 |
| Kapil G             | TVK     | Sholinghur     |        2.16 |             3.13 |                         145 |
| Kamaraj S           | AMMK    | Mannargudi     |       21.39 |            24.49 |                         115 |
| Venkataramanan P    | TVK     | Mylapore       |        5.41 |             5.7  |                         105 |
| Dhilipan Jaishankar | ADMK    | Sankarankovil  |        2.51 |             2.57 |                         103 |
| Nivedha M Murugan   | DMK     | Poompuhar      |       13.52 |            13.57 |                         100 |
| Vignesh M           | TVK     | Musiri         |        0.97 |             0.98 |                         100 |
