# Feature Engineering and Experimental Evaluation

## 1. Objective

The objective of these experiments is to identify behavioral
features suitable for anomaly detection and investigate their
potential transferability from API access behavior to MCP tool
usage.

Different combinations of original and engineered features were
evaluated using a Random Forest classifier.

## 2. Dataset Preparation

The original dataset contained 1,699 records and 12 columns.

| Preprocessing Step | Remaining Records |
|---|---:|
| Original Dataset | 1699 |
| Duplicate Removal | 1678 |
| Missing Value Removal | 1674 |
| Training Set | 1339 |
| Testing Set | 335 |

The unnecessary index column was removed due to its strong
association with the target variable and potential data leakage.

Record identifiers were excluded from model training.

Four records containing missing behavioral measurements were
removed. All four belonged to the outlier class and contained
zero sequence length and zero unique APIs.

A stratified train-test split was applied to preserve the class
distribution.

## 3. Feature Engineering

### 3.1. Mathematical Relationships

During exploratory data analysis, the following mathematical
relationship was observed between existing features:

Estimated Total Calls = sequence_length × num_users

An equivalent estimation was obtained using:

Estimated Total Calls = num_unique_apis / api_access_uniqueness

Both calculations produced matching results across all 1,695
complete records before duplicate removal.

This relationship suggests that sequence_length may represent
an average call count per user. However, its original definition
could not be independently verified.

### 3.2. Calls per Session

The original dataset contains records representing multiple
sessions and users. No single-session records were found in the
cleaned dataset.

Since MCP behavioral analysis is performed at the session level,
an additional feature was introduced.

calls_per_session =
(sequence_length × num_users) / num_sessions

This feature estimates the average number of API calls per
session.

The purpose of this transformation is to reduce the influence
of differences in user and session counts and obtain a feature
that is conceptually closer to MCP session-level call counts.

An aggregated average and an individual session measurement
may still follow different distributions.

### 3.3. Statistical Relationships

Several strong correlations were observed during EDA.

| Feature Pair | Correlation |
|---|---:|
| num_sessions / num_users | 0.954 |
| api_access_uniqueness / num_users | -0.855 |
| api_access_uniqueness / num_sessions | -0.824 |
| num_sessions / num_unique_apis | 0.751 |
| sequence_length / vsession_duration | 0.651 |

The strong correlation between user and session counts suggests
that these features contain overlapping information.

Both features were evaluated separately through feature removal
experiments because their direct applicability to individual
MCP sessions is limited.

## 4. Experimental Setup

All experiments used the following configuration:

- Classifier: Random Forest
- Number of estimators: 200
- Random state: 42
- Validation method: 5-Fold Stratified Cross-Validation
- Training records: 1339
- Positive class: Outlier

The same cross-validation configuration was used to support
consistent comparisons between feature combinations.

## 5. Experiment Definitions

The following abbreviations are used for readability.

| Abbreviation | Feature |
|---|---|
| C | calls_per_session |
| U | api_access_uniqueness |
| I | inter_api_access_duration(sec) |
| D | vsession_duration(min) |
| S | sequence_length(count) |
| A | num_unique_apis |

| Experiment | Feature Combination |
|---|---|
| Exp 1 | All original model features |
| Exp 2 | Baseline excluding num_users and num_sessions |
| Exp 3 | Reduced features + C |
| Exp 4 | Baseline features + C |
| Exp 5 | C, U |
| Exp 6 | U |
| Exp 7 | I, D, S, A |
| Exp 8 | I, D, C, A |
| Exp 9 | I, D, S, U |
| Exp 10 | I, D, C, U |
| Exp 11 | C, U, I |
| Exp 12 | C, U, D |

## 6. Experimental Results

The following results represent mean cross-validation scores.
Precision, recall and F1-score are calculated for the outlier
class.

| Exp | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| 1 | 1.00000 | 1.00000 | 1.00000 | 1.00000 |
| 2 | 0.99925 | 0.99783 | 1.00000 | 0.99891 |
| 3 | 0.99925 | 0.99783 | 1.00000 | 0.99891 |
| 4 | 1.00000 | 1.00000 | 1.00000 | 1.00000 |
| 5 | 0.98431 | 0.98669 | 0.96694 | 0.97662 |
| 6 | 0.95968 | 0.94719 | 0.93389 | 0.94024 |
| 7 | 0.99776 | 0.99780 | 0.99558 | 0.99668 |
| 8 | 0.98806 | 0.99565 | 0.96921 | 0.98211 |
| 9 | 0.99776 | 0.99565 | 0.99780 | 0.99671 |
| 10 | 0.98731 | 0.99120 | 0.97136 | 0.98105 |
| 11 | 0.98282 | 0.98881 | 0.96034 | 0.97429 |
| 12 | 0.98731 | 0.98893 | 0.97358 | 0.98110 |

## 7. Analysis of Experimental Results

### 7.1. Baseline Feature Evaluation

The baseline Random Forest achieved 100% cross-validation
accuracy.

The two most influential features were:

- num_users: 37.13%
- num_sessions: 29.46%

Together, these features accounted for approximately 66.59%
of the model's impurity-based feature importance.

However, their limited variability within individual MCP sessions
reduces their suitability for direct transfer.

The near-perfect classification performance also requires
caution regarding dataset-specific patterns and potential
label-related dependencies.

### 7.2. Effect of Feature Engineering

Experiments 1–4 showed that adding calls_per_session did not
improve accuracy when the larger feature sets were available.

However, comparing Experiment 5 with Experiment 6 demonstrated
an improvement when calls_per_session was combined with
api_access_uniqueness.

| Metric | Exp 6 | Exp 5 |
|---|---:|---:|
| Accuracy | 95.97% | 98.43% |
| F1-score | 94.02% | 97.66% |
| False Positives | 24 | 6 |
| False Negatives | 30 | 15 |

Adding calls_per_session improved accuracy by approximately
2.46 percentage points in this configuration.

Replacing sequence_length with calls_per_session in Experiments
7–10 resulted in a decrease in API classification performance.

Therefore, the contribution of the engineered feature depends
on the selected feature combination.

Its main motivation for transfer evaluation is its conceptual
relationship with session-level call counts.

### 7.3. Temporal Feature Evaluation

Experiments 5, 10, 11 and 12 were compared to investigate
the contribution of temporal features.

| Configuration | Accuracy |
|---|---:|
| Call Count + Diversity | 98.43% |
| Call Count + Diversity + Request Interval | 98.28% |
| Call Count + Diversity + Session Duration | 98.73% |
| All Four Features | 98.73% |

Session duration provided a small accuracy improvement in this
comparison. Adding request interval to Experiment 12 produced
no improvement in mean accuracy.

Both temporal features were retained in Experiment 10 for
preliminary investigation of the behavioral dimensions described
in the project proposal.

Their measurement compatibility remains unresolved.

## 8. Feature Selection

Experiment 10 was selected as the candidate configuration
for MCP transfer evaluation.

| Behavioral Dimension | API Feature | MCP Feature |
|---|---|---|
| Call Count | calls_per_session | calls_per_session |
| Tool Diversity | api_access_uniqueness | tool_uniqueness |
| Request Interval | inter_api_access_duration(sec) | avg_request_interval_sec |
| Session Duration | vsession_duration(min) | session_duration_min |

The selection considers API classification performance,
behavioral relevance and the availability of corresponding
measurements in MCP logs.

The selected configuration contains three original features
and one engineered feature.

## 9. API Test Evaluation

The selected model was trained using 1,339 API records and
evaluated on 335 test records.

| Metric | Result |
|---|---:|
| Accuracy | 98.81% |
| Precision | 98.25% |
| Recall | 98.25% |
| F1-score | 98.25% |

### Confusion Matrix

| Actual / Predicted | Normal | Outlier |
|---|---:|---:|
| Normal | 219 | 2 |
| Outlier | 2 | 112 |

The model correctly classified 331 out of 335 records.

### Feature Importance

| Feature | Importance |
|---|---:|
| api_access_uniqueness | 65.29% |
| inter_api_access_duration(sec) | 21.25% |
| calls_per_session | 10.61% |
| vsession_duration(min) | 2.85% |

The most influential feature was api_access_uniqueness.

These importance values represent relative contributions to
impurity reduction within the Random Forest. They do not
represent individual accuracy improvements.

## 10. Preliminary MCP Transfer Evaluation

A local MCP environment was implemented using three tools
and six controlled scenarios.

A total of 300 tool calls were generated.

The trained API models were applied directly to MCP session
features without retraining.

Two alternative diversity representations were compared.

- Experiment 8: Number of unique APIs or tools.
- Experiment 10: API or tool uniqueness ratio.

### Pilot Results

| Scenario | Calls | Unique Tools | Exp 8 | Exp 10 |
|---|---:|---:|---|---|
| S1 | 5 | 3 | Outlier | Outlier |
| S2 | 15 | 3 | Outlier | Outlier |
| S3 | 30 | 3 | Outlier | Outlier |
| S4 | 50 | 1 | Outlier | Normal |
| S5 | 100 | 3 | Outlier | Outlier |
| S6 | 100 | 1 | Outlier | Normal |

Experiment 8 classified all six scenarios as outliers.
Experiment 10 classified four scenarios as outliers and two
as normal.

These results suggest that the representation of tool diversity
can influence transferred predictions.

The limited number of available MCP tools may contribute to
distribution differences between the two environments.

Since the pilot scenarios were unlabeled, no conclusions about
comparative transfer accuracy can be drawn.

## 11. Limitations

### 11.1. Dataset Aggregation

The API dataset contains aggregated behavioral records across
multiple sessions. MCP features are extracted from individual
sessions.

This difference affects the interpretation of call count and
diversity measurements.

### 11.2. Temporal Feature Compatibility

The following numerical relationship was observed in the
complete API records, allowing for rounding:

vsession_duration ≈ ceil(
    inter_api_access_duration × Estimated Total Calls × 60
)

The relationship raises questions about the measurement units
and calculation methodology of the temporal features.

All six MCP pilot sessions also had durations below the minimum
session duration observed in the API training data.

### 11.3. Domain Shift

API access behavior and MCP tool usage may follow different
statistical distributions.

High classification performance on API data does not guarantee
successful transfer to MCP environments.

### 11.4. Evaluation Limitations

The API test split was also examined during earlier baseline
experiments.

The six MCP pilot scenarios were used for exploratory feature
comparison and should be excluded from the final independent
transfer evaluation.

## 12. Conclusion

The experiments demonstrated that the contribution of engineered
features depends on the selected feature combination.

Experiment 10 achieved 98.73% mean cross-validation accuracy
and 98.81% API test accuracy while covering the four behavioral
dimensions identified in the project proposal.

The preliminary MCP evaluation revealed potential challenges
related to feature aggregation, temporal measurements and
distribution differences.

The next stage will evaluate the fixed API-trained model on
independently labeled MCP sessions without retraining, subject
to verification of feature compatibility.