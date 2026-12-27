# Installation and execution

## Installation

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

## Execution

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

## Output Files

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
