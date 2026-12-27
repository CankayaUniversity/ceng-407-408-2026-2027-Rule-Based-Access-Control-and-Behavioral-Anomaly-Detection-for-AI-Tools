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
