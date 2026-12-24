# Data Preprocessing and Behavioral Anomaly Detection

This directory contains the data preprocessing, feature engineering,
Random Forest experiments, and preliminary MCP transfer evaluation
conducted as part of our graduation project.

## 1. Dataset Overview

The supervised API access behavior dataset contains 1,699 records
and 12 columns.

The following preprocessing steps were applied:

- Removal of the unnecessary index column.
- Removal of 21 duplicate records.
- Removal of 4 records containing missing behavioral values.
- Exclusion of record identifiers from model training.
- Stratified 80/20 train-test split with random_state=42.
- One-hot encoding of categorical features for baseline experiments.

The cleaned dataset contains 1,674 records, including 1,106 normal
and 568 outlier records.

## 2. Feature Engineering

An additional feature called `calls_per_session` was introduced
to estimate the average number of API calls per session.

Estimated Total Calls = sequence_length × num_users

Calls Per Session = Estimated Total Calls / num_sessions

The underlying mathematical relationship was observed across
all 1,695 complete records before duplicate removal.

The interpretation of estimated total calls remains an assumption
because the original calculation methodology could not be
independently verified.

## 3. Model Experiments

Twelve Random Forest experiments were conducted using different
combinations of original and engineered features.

Models were evaluated using 5-fold stratified cross-validation
on the training dataset.

Evaluation metrics include:

- Accuracy
- Precision
- Recall
- F1-score
- Standard deviation
- Confusion matrix
- Feature importance

Detailed experimental results are available in the `results/`
directory.

## 4. Selected Features

Experiment 10 was selected for preliminary MCP transfer evaluation.

| API Feature | MCP Feature |
|---|---|
| calls_per_session | calls_per_session |
| api_access_uniqueness | tool_uniqueness |
| inter_api_access_duration(sec) | avg_request_interval_sec |
| vsession_duration(min) | session_duration_min |

These mappings are experimental approximations and require
further validation.

## 5. Random Forest Configuration

- Number of estimators: 200
- Random state: 42
- Training records: 1,339
- Testing records: 335

### API Test Results

| Metric | Score |
|---|---:|
| Accuracy | 98.81% |
| Outlier Precision | 98.25% |
| Outlier Recall | 98.25% |
| Outlier F1-score | 98.25% |

## 6. MCP Pilot Evaluation

A local MCP environment was implemented with three tools:

- add_numbers
- multiply_numbers
- count_words

Six controlled scenarios were generated, containing a total
of 300 tool calls.

Session-level behavioral features were extracted from MCP logs.
The API-trained models were applied to these features without
retraining.

Experiment 8 and Experiment 10 were compared to investigate
the effect of different tool diversity representations.

The pilot scenarios were unlabeled. Therefore, their predictions
were used for exploratory analysis only.

## 7. Installation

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

## 8. Execution

Run the following commands from the `data_preprocessing`
directory.

### Data Preprocessing

```bash
python preprocessing.py
```

### Feature Selection Experiments

```bash
python experiments.py
```

### Model Training

```bash
python train_final_model.py
```

### MCP Pilot Session Generation

```bash
python mcp_pilot/pilot_sessions.py
```

### MCP Feature Extraction

```bash
python mcp_pilot/feature_extraction.py
```

### MCP Transfer Prediction

```bash
python mcp_pilot/transfer_test.py
```

### Transfer Comparison

```bash
python compare_transfer.py
```

## 9. Limitations

- The API dataset contains aggregated behavioral records,
  whereas MCP features are extracted from individual sessions.
- The original calculation methods and measurement units of
  temporal features require further verification.
- The MCP pilot environment contains only three available tools.
- Pilot predictions cannot establish transfer accuracy without
  independently labeled MCP sessions.

A separate labeled MCP evaluation is required to assess
cross-domain generalization.