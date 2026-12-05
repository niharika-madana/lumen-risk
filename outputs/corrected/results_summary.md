# Results summary

Panel: `../data/coded/panel_corrected_20261205.csv`

## Registered tests (one-sided, Holm-adjusted)

| test   |   n | statistic                |   p_one_sided | effect                                      | ci95             | note                                                       |    p_holm | reject_H0_at_0.05   |
|:-------|----:|:-------------------------|--------------:|:--------------------------------------------|:-----------------|:-----------------------------------------------------------|----------:|:--------------------|
| H1     |  29 | 0->1: 9, 1->0: 1         |     0.0107422 | share 0.38 -> 0.66                          |                  | Cochran's Q p (3 years, n=28): 0.012                       | 0.0537109 | False               |
| H2     |  28 | W = 60.0                 |     0.999708  | median decline -0.330 terms per 1,000 words | [-0.723, -0.047] |                                                            | 1         | False               |
| H3a    |  90 | table [[2, 42], [2, 44]] |     0.674738  | odds ratio 1.05                             | [0.17, 6.35]     | bank-years pooled over two windows; banks can appear twice | 1         | False               |
| H3b    |  76 | table [[2, 21], [1, 52]] |     0.215932  | odds ratio 4.07                             | [0.51, 32.76]    | bank-years pooled over two windows; banks can appear twice | 0.647795  | False               |
| H4     |  31 | U = 80.5 (n1=21, n0=10)  |     0.149481  | rank-biserial 0.23; mean 2.52 vs 3.00       | [-0.17, 0.59]    |                                                            | 0.597926  | False               |

## Exploratory

| test                         |   n | statistic                |   p_one_sided | effect                                 | ci95          | note   |
|:-----------------------------|----:|:-------------------------|--------------:|:---------------------------------------|:--------------|:-------|
| H4 exploratory (FLAI_BEYOND) |  31 | U = 119.5 (n1=21, n0=10) |      0.744957 | rank-biserial -0.14; mean 1.57 vs 1.30 | [-0.51, 0.25] |        |

## Robustness (two-sided, bank-clustered SEs)

| model                                                                                | term            |       coef |       se |   p_two_sided |   n | note                                       |
|:-------------------------------------------------------------------------------------|:----------------|-----------:|---------:|--------------:|----:|:-------------------------------------------|
| H1 logit: COMP_UNDER_RISK ~ year                                                     | C(year)[T.2026] |  1.16479   | 0.410714 |    0.00456792 | 121 | nan                                        |
| H2 OLS: FWD_DENSITY ~ year + log assets                                              | C(year)[T.2026] |  0.349876  | 0.166959 |    0.0361191  | 118 | nan                                        |
| H3a logit: ENF_RISK_ANY ~ COMP_UNDER_RISK + log assets                               | COMP_UNDER_RISK | -0.481198  | 1.07797  |    0.655313   |  90 | nan                                        |
| H3b logit: ENF_RISK_ANY ~ CRO_TO_BOARD + log assets                                  | CRO_TO_BOARD    | -3.64889   | 1.25342  |    0.00360104 |  76 | nan                                        |
| H3a Firth logit: ENF_RISK_ANY ~ COMP_UNDER_RISK + log assets (registered robustness) | COMP_UNDER_RISK | -0.413769  | 0.985449 |    0.677741   |  90 | Firth penalised LR test; SEs not clustered |
| H3b Firth logit: ENF_RISK_ANY ~ CRO_TO_BOARD + log assets (registered robustness)    | CRO_TO_BOARD    | -2.75258   | 1.41455  |    0.0492226  |  76 | Firth penalised LR test; SEs not clustered |
| H4 OLS: FLAI ~ COMP_UNDER_RISK + log assets + year                                   | COMP_UNDER_RISK | -0.0335596 | 0.242745 |    0.890042   | 121 | nan                                        |
| H4 exploratory OLS: FLAI_BEYOND ~ COMP_UNDER_RISK + log assets + year                | COMP_UNDER_RISK |  0.164154  | 0.186001 |    0.377483   | 121 | nan                                        |

## Beyond regulation (descriptive)

|   year | SIZE_BAND   |   bank_years |   flai_mean |   flai_beyond_mean |   share_any_beyond |   adv_methods_mean |   share_any_adv |
|-------:|:------------|-------------:|------------:|-------------------:|-------------------:|-------------------:|----------------:|
|   2016 | 50-100bn    |            5 |     2.4     |           0        |           0        |          0.2       |       0.2       |
|   2016 | <50bn       |           48 |     1.25    |           0.666667 |           0.541667 |          0.0416667 |       0.0416667 |
|   2021 | 50-100bn    |            9 |     2.55556 |           1.55556  |           0.777778 |          0.111111  |       0.111111  |
|   2021 | <50bn       |           36 |     1.97222 |           1.41667  |           0.805556 |          0.0555556 |       0.0555556 |
|   2021 | >=100bn     |            2 |     4       |           0        |           0        |          0         |       0         |
|   2026 | 50-100bn    |           14 |     2.85714 |           1.57143  |           0.785714 |          0.5       |       0.428571  |
|   2026 | <50bn       |           18 |     2.22222 |           1.44444  |           0.888889 |          0.555556  |       0.5       |
|   2026 | >=100bn     |            2 |     3.5     |           0        |           0        |          0.5       |       0.5       |
