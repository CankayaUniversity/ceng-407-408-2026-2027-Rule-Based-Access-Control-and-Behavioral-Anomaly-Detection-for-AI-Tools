# Data Preprocessing and Behavioral Anomaly Detection

This directory contains the exploratory data analysis, preprocessing,
feature engineering, machine learning experiments, and preliminary
MCP transfer evaluation conducted as part of our graduation project.

## 1. Dataset Overview

The supervised API access behavior dataset contains 1,699 records
and 12 columns. It provides labeled behavioral information for
normal and anomalous API access patterns.

The following preprocessing steps were applied:

- Removal of the unnecessary index column.
- Removal of 21 duplicate records.
- Removal of 4 records containing missing behavioral values.
- Exclusion of record identifiers from model training.
- Standardization of temporal features to seconds.
- Stratified 80/20 train-test split with random_state=42.
- One-hot encoding of categorical features for baseline experiments.

| Dataset | Normal | Outlier | Total |
|---|---:|---:|---:|
| Original | 1106 | 593 | 1699 |
| Cleaned | 1106 | 568 | 1674 |
| Training | 885 | 454 | 1339 |
| Testing | 221 | 114 | 335 |

Preprocessing transformations requiring fitting were learned
from training data to reduce the risk of data leakage.

## 2. Exploratory Data Analysis

The following analyses were conducted to understand the dataset
and support feature selection:

- Descriptive statistics
- Missing value analysis
- Duplicate record analysis
- Class distribution
- Feature distributions by classification
- Pearson and Spearman correlation analysis
- Multicollinearity analysis using Variance Inflation Factor (VIF)

The selected four features showed low multicollinearity,
with VIF values ranging from 1.0114 to 1.0398.

In contrast, `num_users` and `num_sessions` exhibited higher
VIF values of 8.6444 and 8.4860, respectively.

## 3. Time Unit Standardization

Temporal features were standardized to seconds across the API
and MCP datasets.

Session Duration was converted from minutes to seconds using:

Session Duration (seconds) = Session Duration (minutes) × 60

Average Request Interval was already expressed in seconds
according to the dataset schema.

All updated models were trained using the standardized features.

The original temporal aggregation methodology requires further
verification.

## 4. Feature Engineering

An additional feature called `calls_per_session` was introduced
to estimate the average number of API calls per session.

Estimated Total Calls = sequence_length × num_users

Calls Per Session = Estimated Total Calls / num_sessions

The mathematical consistency of the estimated call count was
examined across all 1,695 complete records before duplicate removal.

The interpretation of estimated total calls remains an assumption
because the original calculation methodology could not be
independently verified.

The engineered feature was evaluated as an alternative to
Sequence Length.

## 5. Model Experiments and Feature Selection

Twelve Random Forest experiments were conducted using different
combinations of original and engineered features.

Models were evaluated using 5-fold stratified cross-validation
on the training dataset.

Additional analyses included:

- Feature importance
- Ablation study
- Random Forest and Logistic Regression comparison
- API test evaluation

Experiment 9 was selected as the primary model for MCP transfer
evaluation. Experiment 10 was retained as an engineered alternative.

### Selected Feature Mapping

| API Feature | MCP Feature |
|---|---|
| sequence_length(count) | calls_per_session |
| api_access_uniqueness | tool_uniqueness |
| inter_api_access_duration(sec) | avg_request_interval_sec |
| vsession_duration(sec) | session_duration_sec |

Experiment 10 replaces Sequence Length with the engineered
Calls per Session feature.

The observed MCP tool call count is used as an approximate
counterpart of Sequence Length in Experiment 9.

These mappings require further validation because API records
and MCP sessions have different aggregation levels.

## 6. Model Configuration and Results

### Random Forest Configuration

- Number of estimators: 200
- Random state: 42
- Cross-validation folds: 5
- Training records: 1,339
- Testing records: 335

StandardScaler was applied to Logistic Regression through
a preprocessing pipeline. Random Forest models were trained
without numerical scaling.

### Model Comparison

| Model | CV Accuracy | API Test Accuracy | Test F1-score |
|---|---:|---:|---:|
| Exp 9 - Random Forest | 99.776% | 99.70% | 99.56% |
| Logistic Regression | 99.253% | 99.10% | 98.67% |
| Exp 10 - Random Forest | 98.731% | 98.81% | 98.25% |

### Experiment 9 API Test Results

| Metric | Score |
|---|---:|
| Accuracy | 99.70% |
| Outlier Precision | 100.00% |
| Outlier Recall | 99.12% |
| Outlier F1-score | 99.56% |
| False Positives | 0 |
| False Negatives | 1 |

### Feature Importance

| Feature | Importance |
|---|---:|
| API Access Uniqueness | 65.49% |
| Average Request Interval | 21.06% |
| Sequence Length | 9.16% |
| Session Duration | 4.29% |

### Ablation Study

Each feature was individually removed from Experiment 9
to evaluate its contribution to classification performance.

| Removed Feature | CV Accuracy | Accuracy Change (pp) |
|---|---:|---:|
| None | 99.776% | 0.000 |
| Sequence Length | 98.283% | -1.493 |
| API Access Uniqueness | 99.701% | -0.075 |
| Average Request Interval | 99.776% | 0.000 |
| Session Duration | 99.701% | -0.075 |

Removing Sequence Length resulted in the largest accuracy
decrease, indicating its complementary contribution to the
selected feature set.

## 7. MCP Pilot Evaluation

A local MCP environment was implemented with three tools:

- add_numbers
- multiply_numbers
- count_words

Six controlled scenarios were generated, containing a total
of 300 tool calls.

Session-level behavioral features were extracted from MCP logs.
The API-trained models were applied without retraining on MCP data.

### Transfer Comparison

| Scenario | Tool Calls | Exp 9 | Exp 10 |
|---|---:|---|---|
| S1 | 5 | Outlier | Outlier |
| S2 | 15 | Outlier | Outlier |
| S3 | 30 | Outlier | Outlier |
| S4 | 50 | Normal | Normal |
| S5 | 100 | Normal | Outlier |
| S6 | 100 | Normal | Normal |

The models agreed on five of the six scenarios, corresponding
to a prediction agreement of 83.33%.

The pilot scenarios were unlabeled. Therefore, prediction
agreement cannot be interpreted as classification accuracy.

## 8. Domain Shift Analysis

API training records and MCP pilot sessions were compared
to investigate differences in feature distributions.

| Feature | API Median | MCP Median |
|---|---:|---:|
| Sequence Length | 17.164274 | 40 |
| API Access Uniqueness | 0.018045 | 0.065 |
| Average Request Interval (sec) | 0.002750 | 0.087825 |
| Session Duration (sec) | 11940 | 0.404544 |

All six MCP sessions had shorter durations than the minimum
API training duration of 60 seconds.

This observation highlights a potential transfer limitation
caused by differences between aggregated API records and
individual MCP sessions.

## 9. Installation

Python 3.12 was used during development.

Create and activate a virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies.

```bash
python -m pip install -r requirements.txt
```

Place the original dataset at the following location:

```text
data/supervised_dataset.csv
```

## 10. Execution

Run the following commands from the `data_preprocessing`
directory.

### Data Preprocessing and EDA

```bash
python preprocessing.py
python eda.py
```

### Statistical Analysis

```bash
python correlation_analysis.py
python multicollinearity_analysis.py
```

### Model Experiments and Evaluation

```bash
python experiments.py
python ablation_study.py
python model_comparison.py
python visualization.py
```

### Final Model Training

```bash
python train_final_model.py
```

The trained Experiment 9 model is saved as:

```text
models/exp9_seconds.joblib
```

### MCP Pilot Session Generation

```bash
python mcp_pilot/pilot_sessions.py
```

### MCP Feature Extraction

```bash
python mcp_pilot/feature_extraction.py
```

### MCP Transfer Evaluation

```bash
python mcp_pilot/transfer_test.py
python compare_transfer.py
python domain_shift_analysis.py
```

## 11. Output Files

The original experimental results are preserved in `results/`.

Updated experiments using standardized time units and additional
statistical analyses are stored in `results/v2/`.

The updated outputs include:

- Descriptive statistics
- Class and feature distribution plots
- Correlation matrices and heatmap
- VIF results
- Feature importance results
- Cross-validation results
- Ablation study results
- Model comparison results
- API test results
- MCP transfer comparison
- Domain shift analysis

Updated MCP session features and predictions are stored in
`mcp_pilot/logs/` with the `_v2` suffix.

Detailed experimental findings are documented in
[EXPERIMENT_REPORT.md](EXPERIMENT_REPORT.md).

## 12. Limitations

- The API dataset contains aggregated behavioral records,
  whereas MCP features are extracted from individual sessions.
- The original feature calculation and temporal aggregation
  methods require further verification.
- The MCP pilot environment contains only three available tools.
- Single-request sessions were excluded because the average
  request interval requires at least two observations.
- The six pilot scenarios provide limited coverage of MCP behavior.
- High API classification performance does not guarantee
  successful MCP transfer.
- Independently labeled MCP sessions are required to evaluate
  cross-domain classification performance.