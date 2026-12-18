## Abstract

We studied how hourly electricity consumption in Türkiye depends on temperature, time of day, weekday and holidays, using 35,064 hours of 2022–2025 from EPİAŞ and population-weighted weather from Open-Meteo. Consumption follows the working day and the seasons, drops by 28 % on Bayram days, and has a U-shaped relation to temperature with its minimum near 18 °C. A linear model with calendar and degree-hours explains 85 % of the hourly variation. For prediction we compared the methods of the course with the approach we use in Kaggle datathons: the best weather-and-calendar model predicts 2025 with a mean absolute error of 1,165 MWh per hour (MAPE 2.95 %), 42 % below a baseline that repeats last week's value. Most of the gain came from engineered features, not from the boosting library or the ensemble, and the largest remaining error is the yearly level, which weather and calendar cannot see.

| Question | Answer |
|---|---|
| RQ1: distribution | median 38,449 MWh per hour; lowest at 04:00, highest at 11:00; Sunday 16 % below midweek; Bayram days −28.4 % |
| RQ2: temperature | U-shaped; working days: Spearman ρ = −0.68 below 18 °C, +0.92 above |
| RQ3: prediction 2025 | MAE 1,165 MWh (baseline 2,019); one week ahead with lags 925 MWh |
| RQ4: explained variance | R² = 0.851; hour of day alone 0.442; month and temperature overlap |

## 1. Introduction

Electricity consumption in Türkiye changes strongly from hour to hour and from season to season. In 2024 the lowest hour was 20,062 MWh (11 April, 07:00, Ramazan Bayramı) and the highest 57,772 MWh (23 July, 14:00, a hot weekday afternoon). Grid operators plan generation one day to one week ahead, so it matters how much of this change follows from things that are known in advance: the calendar and the weather.

We asked four questions (proposal, Section 3):

1. **RQ1 (descriptive):** How is hourly consumption distributed, and how does it differ by hour of day, weekday, month and holidays?
2. **RQ2 (association):** How is temperature related to consumption? We expected a U-shape: higher demand on both cold and hot days.
3. **RQ3 (prediction):** Can we predict hourly consumption in 2025 from weather and calendar features better than a baseline that repeats the value of the same hour one week earlier?
4. **RQ4 (explanation):** How much of the variation is explained by time of day, weekday, month, holidays and temperature, and how much does the answer depend on the order in which the groups enter?

The project followed the workflow of the course (Week 2): acquire, scrub, explore, model, interpret and communicate. Each step has its own notebook in the repository (Section 9).

## 2. Data

| Source | Content | Rows |
|---|---|---|
| EPİAŞ Transparency Platform | real-time consumption, Türkiye total, hourly, MWh, 2021–2025 | 43,824 |
| Open-Meteo Historical Weather API | temperature, humidity, solar radiation, cloud cover for 8 provinces, hourly, 2022–2025 | 280,512 |
| Python `holidays` package + manual list | public and religious holidays, arife half-days; administrative leave added by hand | 84 + 15 |
| TÜİK ADNKS | end-of-year population of the 8 provinces, for the weights | 8 per year |

**Collection.** One notebook collected all sources on 10 December 2026 in Google Colab (60 monthly requests to EPİAŞ, 8 to Open-Meteo). Every hour of the period is present: no missing, duplicated, zero or negative consumption values and no empty weather values. The API values for 2024 matched a file downloaded by hand from the EPİAŞ website in all 8,784 hours. Religious holiday dates matched the official list of Borsa İstanbul.

**Weather.** The 8 provinces (İstanbul, Ankara, İzmir, Bursa, Antalya, Adana, Konya, Gaziantep) hold about 45 % of the population. Their hourly values are combined into one national value with each year's population weights (İstanbul about 40 %, Ankara 15 %, İzmir 12 %).

**Ethics and licences.** The data contain no personal information: consumption is a national total and weather is per province. EPİAŞ allows reuse with the source named; Open-Meteo data are licensed CC BY 4.0. Every figure names both sources. The EPİAŞ password was kept in Colab secrets and is not in the repository.

## 3. Preprocessing

No hour of 2022–2025 was removed: anomalies are flagged, not deleted. The clean table has 35,064 rows and 23 columns (`hourly_clean_2022_2025.csv`).

| Step | Decision | Reason |
|---|---|---|
| Time stamps | consumption and weather aligned on Europe/Istanbul hours (UTC+3, no daylight saving since 2016) | one row per hour |
| Solar radiation | moved one hour back | Open-Meteo stamps the end of the hour, EPİAŞ the start; after the shift radiation peaks at 12:00–13:00 |
| Calendar flags | holiday, Bayram, half-day (from 13:00), administrative leave, 6 bridge days, earthquake (6–7 Feb 2023), election days | each special day gets its own flag instead of being removed |
| Degree-hours | heating and cooling degree-hours with base 18 °C / 18 °C | best of 36 base pairs in the two validation folds, without the test year |
| Targets | consumption in MWh; ratio to the previous year's mean for tree models; lag of 168 hours for the baseline | tree models cannot extrapolate a rising level |
| UEÇM check | real-time values are 4.7 % above the final settlement values (2024), correlation 0.995 | real-time kept: complete for all years, almost constant gap |

## 4. Methods

**Validation design.** All choices use two time-ordered folds: train on 2022 and validate on 2023, train on 2022–2023 and validate on 2024. The test year 2025 is predicted once, by models trained on 2022–2024 (Week 10). Errors are reported as MAE (main), RMSE and MAPE in MWh per hour. All results use observed weather, so they are an upper bound for a real forecast.

**RQ1 and RQ2.** Medians and interquartile ranges by group (Week 4). Each holiday is compared with the same weekday one and two weeks before and after, leaving out reference days that are special themselves. For RQ2 we use daily values divided by the previous year's mean and compute Spearman's ρ separately below and above 18 °C (Week 5), on all days and on working days only.

**RQ3: two tracks.** Track A uses the methods of the course (Huber, Ch. 15–20): linear regression, k-NN, a decision tree, a random forest and gradient boosting, each with a small grid search. Track B follows the approach we use in Kaggle datathons, based on Hande's competition experience and the published 1st-place solution of the GridUp datathon:

* LightGBM, XGBoost and CatBoost with engineered features: mean temperature and degree-hours of the last 3 to 168 hours, daily extremes, and the distance to the next and last holiday;
* the **4/4 rule** from that solution: a feature group is accepted only if it lowers the MAE in all four runs (2 folds × 2 seeds), and every rejected idea is logged;
* a pool of 35 models (the five Track A models and 30 boosting models with three seeds each) and **greedy ensemble selection** with replacement (Caruana et al., 2004).

**RQ4.** Ordinary least squares on 2022–2024, adding hour, weekday, month, holidays and degree-hours step by step, in the proposal's order and with degree-hours before month, plus the drop in R² when each group is removed from the full model.

## 5. Results

### 5.1 RQ1: Distribution of consumption

Consumption follows the working day: on weekdays the median is above 40,000 MWh from 09:00 to 21:00, and it is lowest at 04:00 (31,233 MWh). Sunday is 16 % below Thursday; Saturday lies in between.

![Figure 1. Daily mean consumption 2022–2025 with its 28-day mean; filled dots are Ramazan and Kurban Bayramı, open dots other public holidays.](fig01_daily_consumption.png)

![Figure 2. Median hourly consumption by weekday and hour, 2022–2025 (thousand MWh).](fig02_hour_weekday_heatmap.png)

The seasons repeat every year with two peaks: July and August are 20–27 % above April and May, and December–January form a smaller winter peak. Only the level moves between years: 2022 and 2023 are almost equal, then the median rises 5.0 % in 2024 and 3.4 % in 2025.

![Figure 3. Median consumption by month, one line per year.](fig03_month_by_year.png)

Holidays are the largest calendar effect after the time of day. The 28 days of Ramazan and Kurban Bayramı are on average 28.4 % below their reference days (from −18.1 % to −35.8 %). The 18 other holidays on weekdays are 9.9 % lower. The 9 on weekends are 7.0 % lower on average but vary widely: some change almost nothing (23 April 2022, 19 May 2024), while New Year’s Day and 1 May still drop by 11–17 % on a weekend.

![Figure 4. Drop of each holiday day against the same weekday one and two weeks before and after; black line: mean.](fig04_holiday_drop.png)

### 5.2 RQ2: Temperature and consumption

The relation is U-shaped, as expected, with its minimum near 18 °C. On working days a linear fit gives about +3.0 % per °C above 18 °C and +0.9 % per °C for each degree colder below it, so the warm side is about three times steeper.

| Days | Temperature | Days (n) | Spearman ρ |
|---|---|---|---|
| Working days | below 18 °C | 580 | −0.68 |
| Working days | 18 °C and above | 402 | +0.92 |
| All days | below 18 °C | 857 | −0.52 |
| All days | 18 °C and above | 604 | +0.78 |

All p-values are below 0.001. The correlation is weaker on all days because weekends and holidays move consumption down at every temperature: a hidden group of the kind shown in Week 5. Cooling has the stronger effect, probably because air conditioning is electric while most heating in Türkiye uses natural gas; our data do not show the cause.

![Figure 5. Daily consumption (ratio to the previous year's mean) against population-weighted temperature.](fig05_temperature_u_shape.png)

### 5.3 RQ3: Predicting 2025

Both tracks beat the one-week baseline by about 41–42 % on 2025. The competition-style approach was clearly better on the validation years (MAE 1,632 against 1,850, −12 %) but only 2 % better on 2025.

| Model | Validation MAE 2023–24 | MAE 2025 | RMSE 2025 | MAPE 2025 |
|---|---|---|---|---|
| Baseline: same hour one week earlier | 1,859 | 2,019 | 3,167 | 5.25 % |
| A: linear regression | 2,195 | 1,790 | 2,304 | 4.56 % |
| A: gradient boosting (best course model) | 1,850 | 1,187 | 1,634 | 3.01 % |
| Ablation: LightGBM on Track A columns | 1,878 | 1,243 | 1,725 | 3.14 % |
| B: CatBoost, best single model | 1,636 | 1,188 | 1,645 | 3.01 % |
| **B: greedy ensemble, 3 models (final)** | **1,632** | **1,165** | **1,616** | **2.95 %** |
| B: equal average of all 35 models | 1,684 | 1,058 | 1,486 | 2.67 % |
| One week ahead: LightGBM + lags of ≥ 168 h | 1,171 | 925 | 1,359 | 2.4 % |

MAE and RMSE in MWh per hour. The equal average was best on 2025 but worst on validation; we did not choose it, because choosing after seeing the test year would turn the test into a second validation set.

![Figure 6. MAE on 2025 (bars) and on the validation years (black ticks); label: MAE and MAPE.](fig06_model_comparison.png)

**Features matter more than the library.** LightGBM with only the course columns (1,878 on validation) is no better than the course models. Three feature groups passed the 4/4 rule and lowered the validation MAE to 1,688; the calendar sine/cosine group lowered the mean but made 2023 worse with both seeds and was rejected.

![Figure 7. Mean validation MAE as feature groups enter LightGBM.](fig07_feature_selection.png)

**More models add little.** From the pool of 35 models, greedy selection kept only 3 (CatBoost 71 %, LightGBM 25 %, a hybrid CatBoost 4 %) and gained 4 MWh on validation. A first run that also offered the baseline gave it 42 % of the weight; we rejected that run, because the baseline brings last week's consumption into a model meant to use only weather and calendar.

![Figure 8. MAE against the number of greedy picks on validation and on 2025.](fig08_ensemble_size.png)

**Where the errors come from.** The daily shape is followed closely (Figure 9). The largest error is a level offset for the whole year: in 2024, when consumption grew 5.4 %, the model was on average 1,668 MWh too low, and removing that single number lowers the MAE from 1,899 to 1,091. Special days add the rest: in 2025 the MAE is 1,104 MWh on normal days, 1,837 on holiday hours and 2,982 on other special hours. A model that may use consumption from one week earlier sees the level and reaches 925 MWh; it answers a one-week-ahead question and is reported beside the main model.

![Figure 9. Actual consumption and the final ensemble in a winter and a summer week of 2025.](fig09_sample_weeks.png)

![Figure 10. MAE of the final ensemble with and without the yearly offset (mean error).](fig10_error_level.png)

**What the model uses.** Hour of day carries 37.5 % of the gain, followed by the length of a run of days off (11.3 %) and the mean temperature of the last 168 and 3 hours (7.9 % and 7.8 %). Seven of the twelve most important features are engineered ones.

![Figure 11. Feature importance of the LightGBM member of the ensemble (share of total gain).](fig11_feature_importance.png)

### 5.4 RQ4: Explained variance

The linear model explains 85 % of the hourly variation of 2022–2024 (R² = 0.851); hour of day alone explains 44 %. The gain of temperature depends on its position: degree-hours add 0.173 when they enter before month but only 0.023 after it, so most of what month explains is temperature. Removing a group from the full model costs 0.251 (hour), 0.100 (weekday), 0.068 (holidays), 0.055 (month) and 0.023 (degree-hours). Adding a yearly trend raises R² to 0.870.

| Step | Proposal order | R² | Gain | Degree-hours before month | R² | Gain |
|---|---|---|---|---|---|---|
| 1 | hour of day | 0.442 | 0.442 | hour of day | 0.442 | 0.442 |
| 2 | + weekday | 0.544 | 0.103 | + weekday | 0.544 | 0.103 |
| 3 | + month | 0.758 | 0.214 | + degree-hours | 0.718 | 0.173 |
| 4 | + holidays | 0.828 | 0.070 | + holidays | 0.796 | 0.078 |
| 5 | + degree-hours | 0.851 | 0.023 | + month | 0.851 | 0.055 |

![Figure 12. R² gained by each group in both orders (left) and lost when the group is removed from the full model (right).](fig12_rq4_r2.png)

## 6. Discussion

**Calendar first, then temperature.** The calendar explains most of the hourly variation; temperature explains about a sixth when it enters before month. For a forecaster this means that holidays and the hour of day must be right before the weather adds value.

**Course methods against competition practice.** On 2025 the best course model (gradient boosting, 1,187 MWh) and the competition-style ensemble (1,165 MWh) are almost equal. The competition approach earned its advantage on the validation years through better features and through its discipline: the 4/4 rule rejected one feature group that looked good on average, and the ensemble run with the baseline was rejected for mixing two forecast horizons. The large pool of models, typical for a datathon where 0.3 % decides a ranking, changed no conclusion here.

**The level is the open problem.** Weather and calendar describe the shape of demand but not its growth. In 2024 growth alone added about 800 MWh to the MAE. Recent consumption (the lag model) or economic indicators would be the natural next features.

## 7. Limitations

1. Observed weather makes all errors smaller than in a real forecast, which would use weather forecasts.
2. Two validation years are few; the 4/4 rule reduces, but does not remove, the risk of choosing by chance.
3. The ratio target assumes no growth from one year to the next.
4. The weather of 8 provinces (45 % of the population) stands for the whole country; the Black Sea coast and the East enter only through consumption.
5. Real-time consumption is 4.7 % above the final settlement values on average, and the gap varies by month (2.1 % to 5.7 %).
6. Associations are not causes: the explanation of the steeper warm side (electric cooling, gas heating) is an interpretation.

## 8. Deviations from the proposal

| Milestone | Proposal | Done | Reason |
|---|---|---|---|
| Collection | private repository; password in `.env` | public repository; password in Colab secrets | can be opened without an account; collection ran in Colab |
| Collection | holiday dates checked against Diyanet / Resmî Gazete | checked against the Borsa İstanbul list | one table for all years |
| Preprocessing | bridge days listed by hand | derived from the calendar (6 days) | rule-based and reproducible |
| Analysis | gradient boosting | sklearn gradient boosting plus LightGBM, XGBoost, CatBoost | to compare course methods with competition practice |
| Analysis | features of the clean table | 15 engineered features, chosen with the 4/4 rule | lower error in every fold and seed |
| Analysis | no ensemble | greedy ensemble of 3 models | competition practice; its value is measured (Figure 8) |
| Visualization | 5 planned figures | the 5 planned figures and 7 more | errors and model choices needed their own figures |
| Teamwork | roles as in the proposal, Section 1 | one member per milestone: collection and preprocessing (Ahmet Serdar Sarı), analysis (Hande Nur Uygun), visualization and presentation (Hude El-Hilali) | see Section 9 |

## 9. Teamwork and reproducibility

| Member | Student ID | Milestones | Work |
|---|---|---|---|
| Ahmet Serdar Sarı | 22COMP1051 | data collection, data preprocessing | `01_data_collection`, `02_first_look`, `03_preprocessing`; data card, collection report, preprocessing log |
| Hande Nur Uygun | 24COMP1051 | analysis and learning | `04_analysis`: RQ1–RQ4, both model tracks, ensemble, test 2025; analysis results report |
| Hude El-Hilali | 23INDE1002 | visualization, presentation | `05_visualization`: the 12 final figures; the presentation |

The split differs from the plan in the proposal (Section 1), where collection, preprocessing and modelling were divided among all three members (Section 8).

| Notebook | Content |
|---|---|
| `01_data_collection.ipynb` | downloads all sources; runs without an account when the raw files exist |
| `02_first_look.ipynb` | first checks, holiday and administrative-leave check |
| `03_preprocessing.ipynb` | clean table, preprocessing log |
| `04_analysis.ipynb` | RQ1–RQ4, both tracks, ensemble, test 2025 (about 35 minutes on 2 CPU cores) |
| `05_visualization.ipynb` | the 12 figures of this report, in report and slide size (under a minute) |

Repository: github.com/Sserdarsar/AIEN4101-PGroup13. All random steps use fixed seeds, so a new run gives the same numbers.

## 10. Use of AI tools

We used Claude (Anthropic), an AI assistant, as a helper in every step of the project: data collection, preprocessing, analysis, visualization, the reports and the presentation. Claude helped us write and debug the notebook code and draft the texts, figures and slides.

The ideas and the decisions were ours: the research questions, the data sources, the preprocessing rules, the comparison of the course methods with the Kaggle datathon approach, the validation design, and the scope of the reports and the presentation. The checking was ours as well: we ran the notebooks, compared the numbers in the reports with the notebook outputs and reviewed every draft. This review found, for example, an over-general statement about holidays on weekends, which we corrected. The group is responsible for the submitted work.

## References

* Huber, F. *Hands-on Introduction to Data Science with Python*, Ch. 5–9 and 15–20 (course textbook of AIEN4101).
* Caruana, R., Niculescu-Mizil, A., Crew, G., Ksikes, A. (2004). Ensemble selection from libraries of models. *Proceedings of the 21st International Conference on Machine Learning (ICML)*.
* GridUp Datathon, 1st-place public solution notebook (Kaggle): validation rule and feature ideas.
* Ke, G. et al. (2017). LightGBM: A highly efficient gradient boosting decision tree. *NeurIPS*.
* Chen, T., Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *KDD*.
* Prokhorenkova, L. et al. (2018). CatBoost: unbiased boosting with categorical features. *NeurIPS*.
* Data: EPİAŞ Transparency Platform (seffaflik.epias.com.tr); Open-Meteo Historical Weather API, CC BY 4.0; TÜİK ADNKS.
