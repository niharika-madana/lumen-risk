# Results summary

Panel: `../data/coded/panel_frozen_20261205.csv`

## Registered tests (one-sided, Holm-adjusted)

| test   |   n | statistic                |   p_one_sided | effect                                      | ci95             | note                                                       |   p_holm | reject_H0_at_0.05   |
|:-------|----:|:-------------------------|--------------:|:--------------------------------------------|:-----------------|:-----------------------------------------------------------|---------:|:--------------------|
| H1     |  23 | 0->1: 4, 1->0: 2         |      0.34375  | share 0.57 -> 0.65                          |                  | Cochran's Q p (3 years, n=23): 0.607                       | 1        | False               |
| H2     |  28 | W = 60.0                 |      0.999708 | median decline -0.330 terms per 1,000 words | [-0.723, -0.047] |                                                            | 1        | False               |
| H3a    |  81 | table [[2, 45], [2, 32]] |      0.80308  | odds ratio 0.71                             | [0.12, 4.36]     | bank-years pooled over two windows; banks can appear twice | 1        | False               |
| H3b    |  46 | table [[2, 12], [1, 31]] |      0.21581  | odds ratio 4.20                             | [0.50, 35.26]    | bank-years pooled over two windows; banks can appear twice | 0.863241 | False               |
| H4     |  27 | U = 60.5 (n1=18, n0=9)   |      0.144872 | rank-biserial 0.25; mean 1.39 vs 2.00       | [-0.25, 0.71]    |                                                            | 0.72436  | False               |

## Exploratory

| test                         |   n | statistic              |   p_one_sided | effect                                | ci95          | note   |
|:-----------------------------|----:|:-----------------------|--------------:|:--------------------------------------|:--------------|:-------|
| H4 exploratory (FLAI_BEYOND) |  27 | U = 68.5 (n1=18, n0=9) |        0.2581 | rank-biserial 0.15; mean 0.94 vs 1.22 | [-0.29, 0.58] |        |

## Robustness (two-sided, bank-clustered SEs)

| model                                                                                | term            |      coef |       se |   p_two_sided |   n | note                                       |
|:-------------------------------------------------------------------------------------|:----------------|----------:|---------:|--------------:|----:|:-------------------------------------------|
| H1 logit: COMP_UNDER_RISK ~ year                                                     | C(year)[T.2026] |  0.553385 | 0.434892 |     0.203208  | 108 | nan                                        |
| H2 OLS: FWD_DENSITY ~ year + log assets                                              | C(year)[T.2026] |  0.349876 | 0.166959 |     0.0361191 | 118 | nan                                        |
| H3a logit: ENF_RISK_ANY ~ COMP_UNDER_RISK + log assets                               | COMP_UNDER_RISK | -0.300449 | 1.17164  |     0.797616  |  81 | nan                                        |
| H3b logit: ENF_RISK_ANY ~ CRO_TO_BOARD + log assets                                  | CRO_TO_BOARD    | -2.25969  | 1.11023  |     0.0418179 |  46 | nan                                        |
| H3a Firth logit: ENF_RISK_ANY ~ COMP_UNDER_RISK + log assets (registered robustness) | COMP_UNDER_RISK | -0.285637 | 0.965208 |     0.741103  |  81 | Firth penalised LR test; SEs not clustered |
| H3b Firth logit: ENF_RISK_ANY ~ CRO_TO_BOARD + log assets (registered robustness)    | CRO_TO_BOARD    | -1.84695  | 1.18827  |     0.1343    |  46 | Firth penalised LR test; SEs not clustered |
| H4 OLS: FLAI ~ COMP_UNDER_RISK + log assets + year                                   | COMP_UNDER_RISK | -0.106736 | 0.261141 |     0.682738  | 108 | nan                                        |
| H4 exploratory OLS: FLAI_BEYOND ~ COMP_UNDER_RISK + log assets + year                | COMP_UNDER_RISK | -0.119288 | 0.232802 |     0.60837   | 108 | nan                                        |

## Beyond regulation (descriptive)

|   year | SIZE_BAND   |   bank_years |   flai_mean |   flai_beyond_mean |   share_any_beyond |   adv_methods_mean |   share_any_adv |
|-------:|:------------|-------------:|------------:|-------------------:|-------------------:|-------------------:|----------------:|
|   2016 | 50-100bn    |            5 |     1       |            0       |           0        |          0.2       |       0.2       |
|   2016 | <50bn       |           48 |     0.5625  |            0.4375  |           0.375    |          0.0416667 |       0.0416667 |
|   2021 | 50-100bn    |            9 |     1.88889 |            1.33333 |           0.777778 |          0.111111  |       0.111111  |
|   2021 | <50bn       |           36 |     1.13889 |            1.11111 |           0.666667 |          0.0555556 |       0.0555556 |
|   2021 | >=100bn     |            2 |     3.5     |            0       |           0        |          0         |       0         |
|   2026 | 50-100bn    |           14 |     1.78571 |            1.14286 |           0.714286 |          0.5       |       0.428571  |
|   2026 | <50bn       |           18 |     1.16667 |            1.05556 |           0.611111 |          0.555556  |       0.5       |
|   2026 | >=100bn     |            2 |     3       |            0       |           0        |          0.5       |       0.5       |
