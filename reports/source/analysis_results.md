## 1. Summary

Weather and calendar explain most of the hourly consumption, and the best weather-and-calendar model predicts 2025 with an MAE of 1,165 MWh (MAPE 2.95 %), 42 % below the one-week baseline. The largest remaining error is not the model but the yearly level: growth from one year to the next cannot be seen in weather or calendar data.

| Item | Result |
|---|---|
| Data | 35,064 hours of 2022–2025 from `hourly_clean_2022_2025.csv`; no rows removed |
| Validation | train 2022 → validate 2023; train 2022–2023 → validate 2024. Every choice uses only these two folds |
| Test | 2025, predicted once by models trained on 2022–2024 |
| RQ1 | median 38,449 MWh per hour (IQR 33,314–42,467); 55 holiday days, on average 18.9 % below comparable days, Ramazan and Kurban Bayramı 28.4 % |
| RQ2 | U-shaped; on working days Spearman ρ = −0.68 below 18 °C and +0.92 from 18 °C |
| RQ3 | 2025 MAE: baseline 2,019 · best course model 1,187 · competition-style ensemble 1,165 · one-week-ahead model with lags 925 MWh |
| RQ4 | R² of the linear model 0.85; hour of day alone 0.44 |
| Notebook | `notebooks/04_analysis.ipynb`; all tables in `data/processed/analysis/`, figures in `reports/figures/` |

All results use observed weather, so they are an upper bound for a real forecast, which would use weather forecasts (proposal, Section 8).

## 2. RQ1: Distribution of hourly consumption

Consumption follows the working day: it is lowest at 04:00, highest at 11:00, and on Sundays about 16 % below midweek. We report medians and IQRs because nights and holidays make the distribution skewed (Week 4).

| Group | Lowest median (MWh) | Highest median (MWh) | Note |
|---|---|---|---|
| Hour of day | 31,233 at 04:00 | 42,282 at 11:00 | a second, smaller peak in the evening |
| Weekday | 33,429 on Sunday | 39,914 on Thursday | Saturday 37,426; Monday has the widest IQR (10,933), probably because its early hours still follow the weekend level |
| Month | 35,459 in April | 45,044 in August | July and August are 20–27 % above April and May; a smaller winter peak in December–January |
| Year | 37,301 in 2023 | 40,484 in 2025 | 2022 and 2023 almost equal, then +5.0 % in 2024 and +3.4 % in 2025 |

**Holidays.** Each of the 55 holiday days of 2022–2025 was compared with the same weekday one and two weeks before and after, leaving out reference days that are themselves special. The 28 days of Ramazan and Kurban Bayramı are on average 28.4 % below their reference days (range −18.1 % to −35.8 %, deepest on Kurban Bayramı, 6 June 2025). The 27 other public holidays are on average 9.0 % lower; holidays that fall on a weekend vary widely (from +0.2 % to −17.2 %): some change almost nothing (23 April 2022, 19 May 2024), but New Year’s Day and 1 May still drop by 11–17 % on a weekend.

![Figure 1. Daily mean consumption with holidays marked (top) and median consumption by weekday and hour (bottom).](fig_rq1_daily_and_heatmap.png)

## 3. RQ2: Temperature and consumption

The relation is U-shaped, as expected: consumption rises both when it gets colder and when it gets warmer than about 18 °C, and the rise on the warm side is steeper. We use daily values and divide daily consumption by the mean of the previous year, so that growth between years does not mix with temperature.

| Days | Temperature | Days (n) | Spearman ρ |
|---|---|---|---|
| Working days | below 18 °C | 580 | −0.68 |
| Working days | 18 °C and above | 402 | +0.92 |
| All days | below 18 °C | 857 | −0.52 |
| All days | 18 °C and above | 604 | +0.78 |

All four p-values are below 0.001. The correlation is weaker on all days because weekends and holidays shift consumption down at every temperature (Figure 2, grey points); this is a hidden-group effect of the kind shown in Week 5. On working days the median ratio rises from about 0.98 at 15–18 °C to about 1.3 above 30 °C, and to about 1.08 at 0–3 °C. Cooling therefore has a larger effect than heating, probably because heating in Türkiye relies largely on natural gas while air conditioning is electric. The data do not show the cause, so this is an interpretation.

![Figure 2. Daily consumption (ratio to the previous year's mean) against population-weighted temperature. Blue: working days; grey: weekends and special days; orange: median of working days in 3 °C bins.](fig_rq2_temperature.png)

## 4. RQ3: Predicting 2025, course methods against a competition-style approach

Both approaches beat the one-week baseline by about 41–42 % on 2025. The competition-style approach is clearly better on the validation years (MAE 1,632 against 1,850, −12 %) but only 2 % better on 2025, and most of its gain comes from engineered features, not from the boosting library or the ensemble.

**Two tracks.** Track A uses the methods of the course (Huber, Ch. 15–20): linear regression, k-NN, a decision tree, a random forest and gradient boosting, each with a small grid search on the two folds. Track B follows the way we work in Kaggle datathons (Hande's experience in competitions, and the published 1st-place solution of the GridUp datathon): LightGBM, XGBoost and CatBoost, engineered features, several seeds and a greedy ensemble. From that solution we took its discipline more than its models: a change is accepted only if it lowers the MAE in all 4 measurements (2 folds × 2 seeds), and every rejected idea is logged. Tree models predict the ratio to the previous year's mean (proposal, Section 8); linear regression predicts MWh with `year` as a feature.

**Track A on the folds.** The best settings were k = 10 for k-NN, depth 12 for the tree, 300 trees with half of the features per split for the random forest, and depth 5 for gradient boosting.

| Model | MAE 2023 | MAE 2024 | Mean MAE |
|---|---|---|---|
| Gradient boosting | 1,521 | 2,180 | 1,850 |
| Random forest | 1,544 | 2,171 | 1,858 |
| Baseline (same hour one week earlier) | 1,676 | 2,042 | 1,859 |
| k-NN | 1,838 | 2,295 | 2,067 |
| Decision tree | 1,820 | 2,389 | 2,105 |
| Linear regression | 1,963 | 2,427 | 2,195 |

MAE in MWh per hour. On the folds, no course model beats the baseline by more than 0.5 %.

**Track B: feature groups with the 4/4 rule.** Starting from the Track A columns, LightGBM added one group at a time, always the one with the largest gain among those that improved all 4 measurements.

| Step | Group | Mean MAE | Better in | Decision |
|---|---|---|---|---|
| 0 | Track A columns | 1,881 | – | start |
| 1 | rolling temperature (last 3–168 h, degree-hour sums) | 1,746 | 4/4 | accepted |
| 2 | distance to holidays, length of a run of days off | 1,696 | 4/4 | accepted |
| 3 | daily maximum and minimum, hours ≥ 30 °C, hot spell | 1,688 | 4/4 | accepted |
| 4 | sine/cosine of hour and day of year, weekend flag | 1,664 | 2/4 | rejected |

The cyclic group lowered the mean MAE but made 2023 worse with both seeds (+6 MWh each), so the rule rejected it: with only two validation years, a gain that appears in one year only may be noise. LightGBM hardly depends on its settings: 500 to 4,000 rounds and 15 to 255 leaves change the MAE by at most 9 MWh.

**Model pool and ensemble.** The pool holds the five Track A models and 30 boosting models: three libraries, three seeds and variants of target, columns and loss. Greedy forward selection with replacement (Caruana et al., 2004) chose only 3 distinct models: CatBoost (weight 0.71), LightGBM with all candidate columns (0.25) and CatBoost on the residual of a linear model (0.04). A first run that also offered the baseline put 42 % of the weight on it; we rejected that run, because the baseline brings last week's consumption into a model meant to use only weather and calendar (Section 5 shows the lag model separately).

**Test year 2025**, every model refitted on 2022–2024 and run once:

| Model | MAE 2023–24 (validation) | MAE 2025 | RMSE 2025 | MAPE 2025 | vs. baseline |
|---|---|---|---|---|---|
| Baseline: same hour one week earlier | 1,859 | 2,019 | 3,167 | 5.25 % | – |
| A: linear regression | 2,195 | 1,790 | 2,304 | 4.56 % | −11 % |
| A: gradient boosting (best course model) | 1,850 | 1,187 | 1,634 | 3.01 % | −41 % |
| Ablation: LightGBM on Track A columns | 1,878 | 1,243 | 1,725 | 3.14 % | −38 % |
| B: CatBoost, best single model | 1,636 | 1,188 | 1,645 | 3.01 % | −41 % |
| B: CatBoost, 3 seeds averaged | 1,642 | 1,181 | 1,625 | 3.00 % | −42 % |
| **B: greedy ensemble, 3 models (final)** | **1,632** | **1,165** | **1,616** | **2.95 %** | **−42 %** |
| B: equal average of all 35 models | 1,684 | 1,058 | 1,486 | 2.67 % | −48 % |

MAE and RMSE in MWh per hour. 100 − MAPE, a plain-language accuracy, is 97.0 % for the final ensemble.

Three readings of the table:

1. **Features matter more than the library.** LightGBM with only the Track A columns (1,878) is no better than the course models; the same model with the selected features reaches 1,688. The ablation separates the two sources of gain.
2. **More models add little.** The ensemble lowers the validation MAE from 1,636 to 1,632 MWh; on 2025 the curve flattens after two picks (Figure 3). In a competition, 0.3 % can decide a ranking; for this question it does not change any conclusion.
3. **The equal average was best on 2025 but worst on the folds.** We did not choose it: choosing after seeing the test year would turn the test into a second validation set. Its validation result did not predict its test result, so one good year is not evidence that it is the better method.

![Figure 3. MAE against ensemble size (greedy picks with replacement) on the validation folds and on 2025. The dashed line marks the chosen size.](fig_rq3_ensemble_size.png)

## 5. RQ3: Where the errors come from

Most of the remaining error is a level offset for the whole year: in 2024, when consumption grew 5.4 %, the ensemble was 1,668 MWh too low on average, and removing that one number lowers the MAE from 1,899 to 1,091 MWh.

| Year | Growth vs. previous year | Mean error (bias) | MAE | MAE without the yearly bias |
|---|---|---|---|---|
| 2023 (validation) | +0.2 % | −272 | 1,365 | 1,348 |
| 2024 (validation) | +5.4 % | −1,668 | 1,899 | 1,091 |
| 2025 (test) | +3.1 % | −458 | 1,165 | 1,102 |

MAE and bias in MWh per hour. The ratio target assumes that a year looks like the previous one; weather and calendar cannot see economic growth, so the error grows with it. Without the bias, the three years are close (1,091–1,348 MWh).

**Special days.** In 2025 the error on normal days is 1,104 MWh, on the 336 holiday hours 1,837 MWh and on the 153 other special hours (half-days, administrative leave, bridge days) 2,982 MWh. These special days occur only a few times a year, so each model has seen few examples. Figure 4 shows one winter and one summer week of 2025; the daily shape is followed closely, and the misses are mostly in the level of the peaks.

**Most important features.** In LightGBM, hour of day carries 37.5 % of the total gain, followed by the length of a run of days off (11.3 %), the 168-hour and 3-hour mean temperature (7.9 % and 7.8 %), the 72-hour cooling degree-hours (6.9 %) and the weekday (5.0 %). Four of the six are Track B features (`fig_rq3_feature_importance.png`).

**One week ahead with lags.** The proposal's fallback gives a model the same information as the baseline: consumption 168 and 336 hours earlier and the mean level of the week that ended 168 hours earlier. No lag shorter than one week is used, so this is a one-week-ahead forecast.

| Model (LightGBM, 3 seeds) | MAE 2023–24 | MAE 2025 | RMSE 2025 | MAPE 2025 |
|---|---|---|---|---|
| Baseline: same hour one week earlier | 1,859 | 2,019 | 3,167 | 5.2 % |
| Track B, weather and calendar only | 1,683 | 1,157 | 1,599 | 2.9 % |
| Track B + one-week lags | 1,171 | 925 | 1,359 | 2.4 % |

The lags lower the validation MAE by 30 %, because last week's level carries the growth that weather and calendar miss. This model answers a different question (forecasting one week ahead), so it is reported next to the main model, not instead of it.

![Figure 4. Actual consumption and the final ensemble in one winter and one summer week of 2025.](fig_rq3_sample_weeks.png)

## 6. RQ4: How much of the variation is explained

The linear model with hour, weekday, month, holidays and degree-hours explains 85 % of the variation of 2022–2024 (R² = 0.851); hour of day alone explains 44 %. How much the other groups add depends on their order, because month and temperature carry much of the same information.

| Step | Order 1 (proposal) | R² | Gain | Order 2 (degree-hours before month) | R² | Gain |
|---|---|---|---|---|---|---|
| 1 | hour of day | 0.442 | 0.442 | hour of day | 0.442 | 0.442 |
| 2 | + weekday | 0.544 | 0.103 | + weekday | 0.544 | 0.103 |
| 3 | + month | 0.758 | 0.214 | + degree-hours | 0.718 | 0.173 |
| 4 | + holidays | 0.828 | 0.070 | + holidays | 0.796 | 0.078 |
| 5 | + degree-hours | 0.851 | 0.023 | + month | 0.851 | 0.055 |

Degree-hours add 0.173 when they come before month but only 0.023 after it, so most of what month explains is temperature. The drop-one comparison gives each group's unique share: removing hour of day costs 0.251, weekday 0.100, holidays 0.068, month 0.055 and degree-hours 0.023. Adding `year` as a trend raises R² from 0.851 to 0.870, the same level effect as in Section 5.

The answer to RQ4 is therefore: the calendar explains most of the variation (hour, weekday and holidays together), and temperature explains about a sixth of it when it is entered before month, but little that month does not already explain.

![Figure 5. Left: R² gained by each group in the two orders. Right: R² lost when the group is removed from the full model.](fig_rq4_r2.png)

## 7. Deviations from the proposal and limitations

| Point | Proposal | Done | Why |
|---|---|---|---|
| Boosting models | "gradient boosting" | sklearn gradient boosting (Track A) and LightGBM, XGBoost, CatBoost (Track B) | to compare the course methods with the competition approach |
| Features | clean table | + 15 engineered features, selected with the 4/4 rule | rolling temperature and holiday distance lowered the MAE in every fold and seed |
| Ensemble | not planned | greedy ensemble of 3 models | competition practice; its effect is measured (Figure 3) |
| Lag model | fallback "extra model" | done, reported separately | it answers a one-week-ahead question |

**Limitations.** (1) Observed weather makes all errors smaller than in a real forecast. (2) Two validation years are few; the 4/4 rule reduces, but does not remove, the risk of choosing by chance. (3) The yearly level is not predictable from our features; the ratio target assumes no growth. (4) The weather of 8 provinces stands for the whole country (preprocessing log, Section 1). (5) The real-time consumption is about 4.7 % above the final settlement values (UEÇM) and the gap varies by month, which adds noise to RQ3 (preprocessing log, Section 2).

## 8. Files and reproducibility

| File | Content |
|---|---|
| `notebooks/04_analysis.ipynb` | the whole analysis, run top to bottom; about 35 minutes on 2 CPU cores, faster in Colab |
| `data/processed/analysis/rq1_*.csv`, `rq2_spearman.csv` | tables of RQ1 and RQ2 |
| `data/processed/analysis/rq3_*.csv` | grid searches, feature selection, model pool, ensemble curve and weights, test results, level bias, errors by day type, feature importance |
| `data/processed/analysis/rq4_*.csv` | nested R² and drop-one |
| `data/processed/analysis/experiment_log.csv` | every experiment with its result and decision, accepted or rejected |
| `data/processed/analysis/predictions_2025.csv` | hourly 2025 predictions of the baseline, the final ensemble and the lag model |
| `reports/figures/fig_*.png` | Figures 1–5 and the feature importance |

All random steps use fixed seeds (0, 1, 2), so a new run gives the same numbers. New packages: `lightgbm`, `xgboost`, `catboost` (installed by the notebook in Colab).

## 9. Use of AI tools

As in every step of the project, we used Claude (Anthropic), an AI assistant, as a helper in this milestone. Claude helped us write and run the code of `notebooks/04_analysis.ipynb` and draft this report.

The ideas and the decisions were ours: the analysis plan of the proposal, the comparison of the course methods with the Kaggle datathon approach (Track B, from Hande's competition experience), the GridUp solution and its validation rule as a source, and the one-week forecast horizon. The checking was ours as well: we compared every number in this report with the files the notebook wrote to `data/processed/analysis/` and reviewed the draft. This review found an over-general statement about holidays on weekends (Section 2), which we corrected. The group is responsible for the submitted work.

## References

Huber, F. *Hands-on Introduction to Data Science with Python*, Ch. 15–20 (course textbook of AIEN4101). · Caruana, R., Niculescu-Mizil, A., Crew, G., Ksikes, A. (2004). Ensemble selection from libraries of models. *Proceedings of the 21st International Conference on Machine Learning (ICML)*. · GridUp Datathon, 1st-place public notebook (Kaggle), used for the validation rule and feature ideas. · Ke, G. et al. (2017). LightGBM. *NeurIPS*. · Chen, T., Guestrin, C. (2016). XGBoost. *KDD*. · Prokhorenkova, L. et al. (2018). CatBoost. *NeurIPS*.
