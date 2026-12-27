# Datasets and Preprocessing

This chapter describes the API dataset, its preparation and the analysis that informed feature selection. The experiments and their results follow the Methodology chapter. Exp 9 and Exp 10 denote the two candidate feature sets defined in Methodology, Section 5. The twelve experiments, the API test and the six-session pilot use seconds for all intervals and durations. The desktop model and one exploratory study use minutes for session duration, and their results are reported separately. We will align the desktop model to seconds in CENG 408. Appendix B gives the licence information of the dataset.

## 1. Dataset and analytical scope

We selected the API Access Behaviour Anomaly Dataset [13] because the supervised file pairs behavioral measurements with binary labels. It supports comparisons of volume, diversity and timing without reading request contents. All retained rows summarize two or more sessions. The MCP pilot observes one session at a time.

The classification column defines two classes, normal and outlier. The raw file contains 1,106 normal and 593 outlier records. The labels come from the dataset provider. An outlier label marks unusual access behavior and does not confirm an attack.

**Table 1. Source dictionary for supervised_dataset.csv**

| Source column | CSV inference | Unit | Meaning and use |
| --- | --- | --- | --- |
| Unnamed: 0 | int64 | Row number | Export index associated with class order. Removed. |
| _id | Text | Identifier | Used in duplicate checks only. |
| inter_api_access_duration(sec) | float64 | Seconds | Reported access interval. Exact averaging rule unknown. |
| api_access_uniqueness | float64 | Ratio | Reported diversity relative to estimated volume. |
| sequence_length(count) | float64 | Count scale | Sequence length. Fractional values suggest aggregation. |
| vsession_duration(min) | int64 | Minutes | Reported duration. Converted to seconds. |
| ip_type | Text | Category | default or datacenter. Baseline only. |
| num_sessions | float64 | Sessions | Session count in the record. |
| num_users | float64 | Users | Number of users represented. |
| num_unique_apis | float64 | APIs | Distinct APIs represented. |
| source | Text | Category | E or F. Meanings undocumented here. |
| classification | Text | Label | normal or outlier. Prediction target. |

The 12 columns include the exported index. IP type has 1,542 default and 157 datacenter records. Source codes E and F account for 1,499 and 200 rows, respectively. The separate remaining dataset uses a different label field. We did not merge its labels into the supervised task. Field meanings above distinguish observed values from assumptions about the source collection process.

## 2. Cleaning and partitioning

**Table 2. Records retained by class**

| Stage | Normal | Outlier | Total | Outlier share |
| --- | --- | --- | --- | --- |
| Raw | 1,106 | 593 | 1,699 | 34.90% |
| Exact repeats removed | 1,106 | 572 | 1,678 | 34.09% |
| Complete records | 1,106 | 568 | 1,674 | 33.93% |
| Training | 885 | 454 | 1,339 | 33.91% |
| Test | 221 | 114 | 335 | 34.03% |

<p align="center"><img src="report-images/image3.png" alt="Figure 1. Class counts after cleaning."></p>

**Figure 1. Class counts after cleaning.**

1\. We removed the exported index and compared all remaining fields, including the ID. The 21 repeated rows were all outliers. After their removal, the IDs were unique.

2\. The same four outliers lacked both interval and uniqueness (4/1,699 or 0.235% per field). Both sequence length and distinct API count were zero. We excluded these rows because median values would imply unobserved activity. No missing cells remained.

3\. We excluded the identifier and class label from the model inputs. Each retained row has at least two sessions. We kept extreme measurements because rare behavior is relevant to the task.

4\. We shuffled the records and split them 80/20 with stratification and seed 42. This preserved the class mix without oversampling. The 1,339 training rows were used for five-fold validation. Earlier baselines already used the test partition.

Overlap check. Eighteen additional records repeated an Exp 9 feature vector. We retained distinct records to preserve observed frequency. Five test rows matched training measurements under each candidate. The reused test split may overstate generalization. We separately evaluated grouped folds within the training partition (Experiments and Experimental Results, Section 3).

## 3. Exploratory data analysis

**Table 3. Training data, 1,339 records. SD is the sample standard deviation.**

| Measurement | Mean | SD | Minimum | Median | Maximum |
| --- | --- | --- | --- | --- | --- |
| Sequence | 63.255 | 222.952 | 2 | 17.164274 | 3,303 |
| Uniqueness | 0.169913 | 0.280665 | 0.001518 | 0.018045 | 1 |
| Interval (s) | 1.521862 | 23.910 | 0.000003 | 0.002750 | 852.93 |
| Duration (s) | 323,359.76 | 2,200,130 | 60 | 11,940 | 72,867,000 |
| Users | 424.72 | 1,005.28 | 1 | 144 | 8,109 |
| Sessions | 577.85 | 1,218.15 | 2 | 169 | 8,874 |
| Distinct APIs | 69.39 | 84.22 | 1 | 38 | 524 |

Interval and duration have long right tails. The median interval is about 2.75 milliseconds, while the mean exceeds a second. The median better describes a typical observation. We retained the extremes because rare activity is relevant to anomaly detection.

**Table 4. Training medians and Spearman association with the outlier indicator**

| Measurement | Normal | Outlier | Rank correlation |
| --- | --- | --- | --- |
| Sequence | 16.72 | 21 | 0.068 |
| Uniqueness | 0.01145 | 0.4286 | 0.813 |
| Interval (s) | 0.001014 | 0.102 | 0.635 |
| Duration (s) | 11,700 | 13,560 | -0.099 |
| Users | 221 | 1 | -0.836 |
| Sessions | 280 | 3 | -0.812 |
| Distinct APIs | 69 | 10 | -0.652 |
| Calls/session | 14.36 | 5.45 | -0.283 |

We retained text labels for fitting. For correlation only, we coded normal as 0 and outlier as 1. For evaluation, outlier is the positive class. We used class names to retrieve model scores. No ordering was imposed on source or IP categories.

## 4. How distributions informed selection

<p align="center"><img src="report-images/image4.png" alt="Figure 2. Training distributions by class on logarithmic axes."></p>

**Figure 2. Training distributions by class on logarithmic axes.**

User count separates the source labels perfectly. All 568 cleaned outliers have one user. All 1,106 normal records have more than one. This can explain perfect baseline performance without establishing that single-user MCP activity is anomalous. It does not establish how the source labels were created.

• Volume. Sequence length has overlapping central values but a long outlier tail. A weak marginal rank association can coexist with strong predictive interactions.

• Diversity. The outlier median uniqueness is about 37 times the normal median. Relative diversity captures reuse. Absolute API counts depend on how many tools are available.

• Timing. The median request interval is about 100 times higher for outliers. Duration medians are closer. We kept both dimensions for the timing comparison and tested each by removal.

• Excluded inputs. User and session counts describe groups. A single session lacks the same scope. IP type and source are environment-specific. IDs and the index can encode record identity or ordering. Exp 10 still uses user and session counts indirectly.

The logarithmic axes affect the display only. Random Forest received unscaled measurements. Exp 9 and Exp 10 exclude direct user and session counts.

## 5. Time conversion and feature engineering

**Table 5. Automatic conversions. Source units appear only to document conversion.**

| Example | Original duration (min) | Model duration (s) | Interval before and after (s) |
| --- | --- | --- | --- |
| First API record | 5,405 | 324,300 | 0.000812214 |
| Second API record | 519 | 31,140 | 0.000063246 |

Duration in seconds = duration in minutes × 60. The API preprocessing script replaces vsession_duration(min) with vsession_duration(sec). MCP extraction computes elapsed seconds directly from request starts. Both pipelines preserve the interval in seconds. We trained the updated forest on seconds and saved it as models/exp9_seconds.joblib. The desktop prototype still uses an earlier model file that expects minutes. Methodology, Section 7 describes this difference. Matching units cannot resolve an unknown aggregation rule.

Original fields. Sequence length, uniqueness, interval and duration all originate in the CSV. Changing duration units adds no independent predictor.

Engineered alternative. Let L denote sequence length, P users, S sessions, D distinct APIs and a the supplied uniqueness ratio.

• Estimated total calls = L × P. This is an intermediate value.

• Estimated calls per session = (L × P) / S.

• Numerical check: a ≈ D / (L × P). Equivalently, L × P ≈ D / a.

The estimates agreed within numerical tolerance on 1,695 complete records before deduplication. Four yielded fewer estimated calls than sessions. We retained them because the calculation is a proxy and the original event definition remains unknown. This identity does not prove that L is a per-user average.

## 6. Correlation analysis

<p align="center"><img src="report-images/image5.png" alt="Figure 3. Rank correlations in the training partition."></p>

**Figure 3. Rank correlations in the training partition.**

**Table 6. Audit of the five previously reported rank correlations**

| Pair | Original CSV | Training |
| --- | --- | --- |
| Sessions and users | 0.954 | 0.957 |
| Uniqueness and users | −0.855 | −0.849 |
| Uniqueness and sessions | −0.824 | −0.821 |
| Sessions and distinct APIs | 0.751 | 0.759 |
| Sequence and duration | 0.651 | 0.658 |

All five earlier values match Spearman correlations on the raw records with pairwise omission of missing cells. More sessions tend to accompany more users and distinct APIs. Higher activity counts tend to accompany lower uniqueness. Because ratios share terms with counts, part of the relationship may be mathematical. Correlation does not establish causality.

The raw matrix includes the numeric export index for audit only. The training matrix replaces it with estimated calls per session. The outlier indicator is included for interpretation and excluded from predictors.

## 7. Multicollinearity

F1 denotes sequence length, F2 uniqueness, F3 request interval and F4 duration. These feature labels are distinct from the F1 classification score.

**Table 7. Exp 9 training matrix, Spearman**

| Input | F1 | F2 | F3 | F4 |
| --- | --- | --- | --- | --- |
| F1 | 1.000 | -0.177 | 0.281 | 0.658 |
| F2 | -0.177 | 1.000 | 0.581 | -0.233 |
| F3 | 0.281 | 0.581 | 1.000 | 0.529 |
| F4 | 0.658 | -0.233 | 0.529 | 1.000 |

**Table 8. Exp 9 training matrix, Pearson**

| Input | F1 | F2 | F3 | F4 |
| --- | --- | --- | --- | --- |
| F1 | 1.000 | -0.080 | -0.006 | 0.113 |
| F2 | -0.080 | 1.000 | 0.070 | -0.002 |
| F3 | -0.006 | 0.070 | 1.000 | 0.159 |
| F4 | 0.113 | -0.002 | 0.159 | 1.000 |

Sequence and duration tend to rise together in rank (0.658), while their linear correlation is only 0.113. Extreme values and nonlinear relationships can produce this gap. We therefore checked linear dependence separately.

We regressed each training input on the other inputs with an intercept and calculated the variance inflation factor as VIF = 1 / (1 − R²) [14]. We use 5 as a review threshold and 10 as a strong warning. These are screening conventions.

**Table 9. Variance inflation factors by predictor set**

| Input | Exp 9 | Exp 10 | Seven original numeric predictors |
| --- | --- | --- | --- |
| Sequence | 1.0136 | — | 1.0242 |
| Uniqueness | 1.0114 | 1.0413 | 1.2123 |
| Interval (s) | 1.0264 | 1.0280 | 1.0285 |
| Duration (s) | 1.0398 | 1.0818 | 1.0414 |
| Users | — | — | 8.6444 |
| Sessions | — | — | 8.4860 |
| Distinct APIs | — | — | 1.4198 |
| Calls/session | — | 1.0537 | — |

Users and sessions exceed 8 in the larger set. Exp 9 values range from 1.0114 to 1.0398. Low VIF rules out strong linear redundancy under this specification but cannot exclude nonlinear dependence. We used feature removal to assess the forest directly.

# Experiments and Experimental Results

This chapter reports the results of the experiments described in Methodology. Our raw experimental records are available in the project repository [16]. Exp 9 is the primary candidate for transfer evaluation. It missed one of 454 outliers in cross-validation, while Exp 10 missed 13. The six MCP pilot sessions have no independent labels, so the comparison supports only the choice of an API model. Model times are in seconds, except in Section 7, which used an earlier minute-based input.

## 1. Twelve controlled experiments

We used 200-tree Random Forests with seed 42 and five shuffled stratified folds on the 1,339 training records. Each validation row contributes one prediction. Metrics are fold means in percent. FP and FN are total false alarms and missed outliers. Precision, recall and F1 refer to outliers. Because all runs use one seed, the table does not show how the results vary with random initialization. In CENG 408, we will repeat the runs with multiple seeds and report averages to observe this sensitivity.

**Table 10. Training cross-validation, seconds-based rerun**

| Run | Inputs | Accuracy | Precision | Recall | F1 | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E1 | All nine | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 |
| E2 | Reduced | 99.93 | 99.78 | 100.00 | 99.89 | 1 | 0 |
| E3 | Reduced + C | 99.93 | 99.78 | 100.00 | 99.89 | 1 | 0 |
| E4 | All nine + C | 100.00 | 100.00 | 100.00 | 100.00 | 0 | 0 |
| E5 | C U | 98.43 | 98.67 | 96.69 | 97.66 | 6 | 15 |
| E6 | U | 95.97 | 94.72 | 93.39 | 94.02 | 24 | 30 |
| E7 | I T L D | 99.78 | 99.78 | 99.56 | 99.67 | 1 | 2 |
| E8 | I T C D | 98.81 | 99.57 | 96.92 | 98.21 | 2 | 14 |
| E9 | I U L T | 99.78 | 99.57 | 99.78 | 99.67 | 2 | 1 |
| E10 | C U I T | 98.73 | 99.12 | 97.14 | 98.11 | 4 | 13 |
| E11 | C U I | 98.28 | 98.88 | 96.03 | 97.43 | 5 | 18 |
| E12 | C U T | 98.73 | 98.89 | 97.36 | 98.11 | 5 | 12 |

L = sequence, U = uniqueness, I = interval, T = duration, D = distinct APIs, C = estimated calls per session. Reduced removes users and sessions. Categorical baselines use training-fold one-hot encoding.

<p align="center"><img src="report-images/image7.png" alt="Figure 4. Mean validation metrics for the twelve forests."></p>

**Figure 4. Mean validation metrics for the twelve forests.**

Adding C to uniqueness alone raised accuracy by 2.46 percentage points. It gave no gain in E1–E4. Replacing sequence length increased missed outliers by 12 in each matched pair (E7/E8 and E9/E10). E12 matched E10 accuracy without interval.

## 2. Feature importance and removal

<p align="center"><img src="report-images/image8.png" alt="Figure 5. Exp 9 impurity importance."></p>

**Figure 5. Exp 9 impurity importance.**

Exp 9 importance was 65.49% for uniqueness, 21.06% for interval, 9.16% for sequence length and 4.29% for duration. Exp 10 assigned 65.29%, 21.25%, 10.61% and 2.85% respectively, with estimated calls replacing sequence length. Uniqueness has the strongest rank association with the label among Exp 9 inputs and the highest impurity importance. Duration has the lowest importance. These percentages describe how trees split training data and cannot be interpreted as percentage points of accuracy.

**Table 11. Retrained forests on matched folds. Change is accuracy minus Exp 9 in percentage points.**

| Retained | Acc. % | Change | Prec. % | Rec. % | F1 % | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1+F2+F3+F4 | 99.78 | +0.000 | 99.57 | 99.78 | 99.67 | 2 | 1 |
| A: F2+F3+F4 | 98.28 | -1.493 | 98.45 | 96.48 | 97.44 | 7 | 16 |
| B: F1+F3+F4 | 99.70 | -0.075 | 100.00 | 99.12 | 99.55 | 0 | 4 |
| C: F1+F2+F4 | 99.78 | +0.000 | 99.57 | 99.78 | 99.67 | 2 | 1 |
| D: F1+F2+F3 | 99.70 | -0.075 | 99.35 | 99.78 | 99.56 | 3 | 1 |

<p align="center"><img src="report-images/image9.png" alt="Figure 6. Accuracy loss after removing each input."></p>

**Figure 6. Accuracy loss after removing each input.**

Removing sequence length caused the largest loss, with 15 additional misses and a 2.23-point decline in F1. The weak marginal relationship hides useful joint information. Removing interval left aggregate metrics unchanged. We retain it to study timing, without claiming a measured accuracy benefit.

## 3. API evaluation and reproducibility

We compared the forest with a linear baseline using Exp 9 inputs. Each Logistic Regression pipeline fitted StandardScaler on training rows only. Forests used unscaled inputs. No model used per-row normalization.

**Table 12. Matched cross-validation, 1,339 training records**

| Run | Accuracy % | Precision % | Recall % | F1 % | FP | FN |
| --- | --- | --- | --- | --- | --- | --- |
| E9 | 99.78 | 99.57 | 99.78 | 99.67 | 2 | 1 |
| E10 | 98.73 | 99.12 | 97.14 | 98.11 | 4 | 13 |
| LR | 99.25 | 100.00 | 97.79 | 98.88 | 0 | 10 |

**Table 13. Reused API test partition, 335 records**

| Run | Acc. % | Prec. % | Rec. % | F1 % | TN | FP | FN | TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E9 | 99.70 | 100.00 | 99.12 | 99.56 | 221 | 0 | 1 | 113 |
| E10 | 98.81 | 98.25 | 98.25 | 98.25 | 219 | 2 | 2 | 112 |
| LR | 99.10 | 100.00 | 97.37 | 98.67 | 221 | 0 | 3 | 111 |

Exp 9 missed nine fewer validation outliers than Logistic Regression at the cost of two more false alarms. We favored recall and retained the four original features. Exp 7 tied Exp 9 on accuracy but missed one more outlier. Its distinct count depends on the available tool inventory.

<p align="center"><img src="report-images/image10.png" alt="Figure 7. Cross-validation and API test accuracy."></p>

**Figure 7. Cross-validation and API test accuracy.**

Supplementary grouped check. This check is not part of the results/v2 scripts. Within the training partition, we kept records matching either candidate vector in the same group. Five stratified group folds had zero exact vector overlap. E9 missed 1 outlier and E10 missed 14. This supports the ranking on API data without resolving overlap in the reused test split.

**Explaining the two Exp 10 scores**

An earlier rerun published on the project Wiki reported 99.10% for Exp 10 on the test partition instead of 98.81%. We examined this difference in a separate diagnostic that is not part of the results/v2 scripts. We refitted all 24 column orders with identical data, versions and seed, and used the same order for prediction. Eight orders gave 331/335 (98.81%). Sixteen gave 332/335 (99.10%). A forest samples feature positions during fitting, so changing the column order can change its splits even with the same seed.

**Table 14. Diagnostic example, fixed cleaned row indices**

| Training order | FP | FN | Misclassified indices |
| --- | --- | --- | --- |
| C U I T (prespecified) | 2 | 2 | 1123, 391, 1232, 242 |
| C U T I | 1 | 2 | 1123, 1232, 242 |

The additional correct prediction was a normal record at index 391. The diagnostic reproduces both scores but cannot identify the cause of the earlier rerun without its exact inputs and configuration. We keep the prespecified 98.81% result. We did not select a column order using test performance.

## 4. Selection of Exp 9 for the desktop prototype

Exp 1 and Exp 4 achieved perfect cross-validation scores on the API data. Their predictors include multi-user and multi-session aggregates that the desktop client cannot observe within one MCP session. Exp 9 uses four quantities with direct runtime counterparts, including the observed request count. Exp 10 replaces sequence length with an estimated calls-per-session feature.

Between these two candidates, Exp 9 missed fewer outliers in cross-validation (1 versus 13) and reached 99.70% accuracy and 99.56% outlier F1 on the 335-row test partition. Exp 10 reached 98.81% and 98.25%. We therefore used Exp 9 in the prototype. Its relative performance on independently labeled MCP sessions remains unknown.

## 5. MCP mapping and domain shift

Limitation of the pilot sessions. The MCP results in Sections 5 and 6 come from six artificial sessions. A script repeated one or three tools with fixed arguments and fixed pauses of 0, 0.2 or 0.5 seconds. Such a small number of artificial sessions cannot give accurate results about MCP behavior, and we report no accuracy value for them. In CENG 408, we will define and publish a realistic session procedure before collecting data. It will specify the user tasks, the available tools, the request timing, the start and end of a session, the labeling criteria and the number of sessions.

**Table 15. Working definitions. N counts calls, K distinct tools and T elapsed seconds between first and last request starts.**

| API measure | MCP calculation | Main limitation |
| --- | --- | --- |
| F1 · Sequence length | N | Source aggregation unknown |
| F2 · Uniqueness | K / N | Three tools available |
| F3 · Interval (s) | T / (N − 1) | Requires at least two calls |
| F4 · Duration (s) | T | Excludes final response time |
| Exp 10 · Calls/session | N | API average versus one session |

**Table 16. Distribution comparison. Six pilot values are descriptive only.**

| Measure | API training range | API median | MCP range | MCP median |
| --- | --- | --- | --- | --- |
| Sequence | 2 – 3,303 | 17.16 | 5 – 100 | 40 |
| Uniqueness | 0.001518 – 1 | 0.01805 | 0.01 – 0.6 | 0.065 |
| Interval (s) | 0.000003 – 852.93 | 0.002750 | 0.001103 – 0.506003 | 0.087825 |
| Duration (s) | 60 – 72,867,000 | 11,940 | 0.057766 – 7.084048 | 0.404544 |
| Calls/session | 0.8889 – 385 | 13.28 | 5 – 100 | 40 |

Every pilot duration was below the training minimum of 60 seconds. Even the longest pilot lasted only 7.08 seconds. The other three Exp 9 inputs fell within the training ranges, but their medians differed. Six observations cannot establish how frequently these differences occur in wider use.

For MCP, call count multiplied by uniqueness must equal an integer from 1 to 3. For Exp 10 API inputs, the product equals distinct APIs divided by sessions under the observed identity. This can be fractional. The two environments therefore differ even where individual feature ranges overlap.

**One-request boundary case**

With one call, there is no interval between requests. We excluded single-call sessions from the pilot and did not measure their performance. The desktop monitor waits for a second call while access rules continue to apply.

## 6. Six-session transfer pilot

We applied both API-trained forests without fitting on MCP data. We grouped calls by session ID and sorted them by elapsed seconds. The six sessions used add_numbers, multiply_numbers and count_words. Scores are uncalibrated outlier estimates. O means outlier and N means normal.

**Table 17. Observed features and predictions for 300 tool calls**

| ID | Calls | Tools | Ratio | Interval (s) | Duration (s) | E9 | E10 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 5 | 3 | 0.60 | 0.174472 | 0.697887 | O 1.000 | O 1.000 |
| S2 | 15 | 3 | 0.20 | 0.506003 | 7.084048 | O 1.000 | O 0.985 |
| S3 | 30 | 3 | 0.10 | 0.206212 | 5.980139 | O 0.945 | O 0.960 |
| S4 | 50 | 1 | 0.02 | 0.001179 | 0.057766 | N 0.070 | N 0.420 |
| S5 | 100 | 3 | 0.03 | 0.001123 | 0.111202 | N 0.130 | O 0.695 |
| S6 | 100 | 1 | 0.01 | 0.001103 | 0.109195 | N 0.075 | N 0.345 |

<p align="center"><img src="report-images/image11.png" alt="Figure 8. API training and MCP pilot feature distributions."></p>

**Figure 8. API training and MCP pilot feature distributions.**

The two models agreed on 5/6 sessions (83.33%). Exp 9 flagged three sessions and Exp 10 flagged four. They disagreed only on S5. S5 and S6 each contain 100 calls and similar timings. With three tools in S5 and one in S6, Exp 10 shifted from 0.695 to 0.345. Several measurements differ, so the comparison cannot isolate a causal effect.

No MCP accuracy is reported. The six sessions lack independent labels. Policy denials and anomaly labels are separate outcomes.

## 7. Exploratory study with scripted scenario labels

The experiments/mcp-transfer-evaluation branch contains a second exploratory study. It uses 96 pairs of scripted sessions. Each pair shares four earlier sessions and has two target sessions. One target keeps the expected tool set and the other deviates from the scripted task. The study used the API-trained Exp 10 forest with the earlier minute-based input. A deviation is the positive class.

| Input of the Exp 10 forest | TN | FP | FN | TP | Accuracy |
| --- | --- | --- | --- | --- | --- |
| Current session only | 15 | 81 | 15 | 81 | 50.0% |
| Current session pooled with four earlier sessions | 89 | 7 | 80 | 16 | 54.7% |

Scoring the current session alone raised 81 false alarms and missed 15 deviations. Pooling reduced the false alarms to 7 but missed 80 deviations. With equal class sizes, both accuracies are close to the 50% expected from random guessing. The labels describe scenarios written by the team and are not independent labels of real behavior. The values therefore do not estimate accuracy in real MCP use. These sessions will be excluded from the CENG 408 evaluation.

## 8. Access rule checks

We tested permission checks and argument validation on a separate stdio server with the three pilot tools. The test suite sent 39 requests through MCP clients. Of these, 12 were expected to be allowed, 13 to be refused because the tool was not permitted and 14 to be rejected because of invalid arguments. All 39 responses and audit events matched the expected result. A second test confirmed that missing or malformed policy files grant no permission. The suite does not cover the file tools or the interface of the desktop application.

## 9. Evaluation boundary and reproduction

Decision. We use Exp 9 as the provisional candidate for independent evaluation and retain Exp 10 to document the engineered alternative. Training Exp 9 on seconds instead of minutes left all six pilot scores unchanged.

Before the formal transfer evaluation, the following steps are required.

1\. Verify source aggregation and timing definitions. If a common definition cannot be supported, revisit the input set or choose a compatible labeled API dataset.

2\. Fix the ordered feature schema, preprocessing, trained forest and decision rule before assessing new MCP sessions. Label those sessions independently of predictions. Exclude the six pilot sessions.

3\. Report accuracy, outlier precision, recall, F1 and confusion matrices separately for API and MCP data. Track sessions too short to score.

4\. Evaluate access checks on the desktop application with at least 30 cases across permitted, unauthorized and invalid requests. Measure check overhead separately from model latency.

Reproduction. The README in the data_preprocessing directory lists the steps in order. The reported values come from the experiment results, API test results and the Exp 9 and Exp 10 pilot comparison in results/v2. The older transfer_comparison.csv compares Exp 8 and Exp 10. Regenerating live calls may change their timing.

**Reproducing the pilot**

From data_preprocessing, run the following commands after installing the dependencies and placing the source CSV in data/. The saved session summary lets you score the same six sessions without regenerating the calls.

```bash
python train_final_model.py
python mcp_pilot/transfer_test.py
python compare_transfer.py
python domain_shift_analysis.py
```

The scripts read pilot_session_features_v2.csv. To collect new timings, run python mcp_pilot/pilot_sessions.py and then python mcp_pilot/feature_extraction.py before scoring. Preserve the original session file separately for comparisons.
