# Results and scope

## Evaluation

The development period was April 2021–March 2022 (the first six months provided history; October–March served as rolling development evaluation). The frozen time-external evaluation used April 2022–March 2023: 7,528,975 released execution records and 48,308,076.55 observed nonzero-exit-associated allocated node-hours. Scores were computed at submission and kept fixed. Review ticks used a continuous queue, including March 2022 warm-up. The main rule planned 20 reviews per hour with maximum candidate age four hours.

| Rule | Coverage (%) |
|---|---:|
| FIFO | 28.24 |
| Requested nodes | 52.70 |
| Shrunk raw historical burden | 57.45 |
| Historical nonzero probability × requested nodes | 59.60 |
| CatBoost two-stage | 59.49 |
| LightGBM normalized Tweedie | 60.19 |
| Account-by-size cross-shrinkage | 60.59 |
| Main shrinkage score | 60.76 |

The main method selected 159,279 evaluation records. The baseline selected 159,462. Planned capacity was identical (175,200 review opportunities), not realized selection count. The gain over node ranking was 3,891,770.65 associated node-hours; this is not a causal saving.

## Inference

The primary model comparisons and two decision comparisons are in [paired-comparisons.csv](../data/paired-comparisons.csv). A paired circular block bootstrap sampled days within each month (7-day blocks, 4,000 draws). The reported two-sided 95% percentile intervals describe fixed replay trajectories; adjusted one-sided lower bounds correspond to the preregistered comparison families (three model, two decision). Passing required an observed increment at least the preset threshold, at least eight positive months, and a positive adjusted lower bound. These criteria do not require the interval lower bound to exceed the practical threshold.

Relative to cross-shrinkage, the observed gain was 0.17 percentage points (7-day interval −0.31 to 0.63); superiority over all alternative models is not established. Two tree models achieved lower MAE and RMSE despite slightly lower coverage; see [prediction errors](../data/prediction-errors.csv).

## Capacity and timing

At identical planned hourly capacity, reviewing five jobs every 15 minutes rather than twenty every hour increased coverage from 60.76% to 67.83% (7.08 pp; interval 6.25–7.88 pp). This compares scheduling of a hypothetical review service, not measured real staffing or costs.

## Stress tests

The fixed-selection contribution analysis removed the contributions of each month's largest 100 observed burdens (79.4% of the total increment remained) or five largest positive-contribution accounts (about 21% remained). No model was refitted or queue replay reranked for this calculation. See [concentration sensitivity](../data/concentration-sensitivity.csv).

The measurement sensitivity table allows downward correction of the observed outcome, not arbitrary label error. Under worst-case allocation of a correction budget of 8.06% of total observed burden, the increment over node ranking can fall to zero. This is a conditional sensitivity threshold, not an estimated error rate. The same-code lower bound imposes proportional corrections within exit-code groups.

The data do not establish actual waste, intervention effectiveness, review cost or cross-system performance.
