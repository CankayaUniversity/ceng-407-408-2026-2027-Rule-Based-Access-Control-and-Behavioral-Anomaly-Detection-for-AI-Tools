# CENG 407 Core 4 Preprocessing, Frozen Baselines & MCP Pilot Demo

Individual CENG 407 submission package on branch `feature/core4-pilot-demo` for **Rule-Based Access Control and Behavioral Anomaly Detection for AI Tools**. It documents exploratory inspection, deduplication, Core 4 feature reduction, frozen baseline artifacts, and local policy-gated MCP pilot verification without modifying `main`.

## Architectural Boundaries

- **Authoritative enforcement:** Access decisions (`ALLOW` / `DENY`) are made exclusively by `mcp_demo_pilot/policy.json` and `mcp_demo_pilot/pilot_gateway_demo.py` before tool execution.
- **Advisory-only ML:** Frozen scikit-learn models (`rf_core4_dedup.joblib`, `lr_core4_dedup.joblib`, plus pipeline variants) score behavior for observation only; they never block, grant, or override access.
- **Privacy & logging:** `pilot_audit_log.csv` avoids persisting raw tool arguments. Denied calls are recorded as `SKIPPED` (no behavioral sequence executed), and single-call sessions are not evaluated for inter-call intervals.
- **No MCP retraining:** Models were not retrained on MCP logs. Pilot runs verify gateway flow, policy enforcement, and logging hygiene—not labeled MCP transfer accuracy.

## Dataset & Preprocessing Summary

- **Source inspection:** Labeled supervised subset starts at **1,699 rows × 12 columns** (auxiliary/remaining subset is separate and not used as supervised training ground truth).
- **Environment note:** Executed on **Python 3.14**; because `ydata-profiling` hit compatibility/dependency issues (`tabulate`), inspection relied on lightweight summary checks (`eda_summary_check.md`).
- **Key findings:** 4 missing values each in `inter_api_access_duration(sec)` and `api_access_uniqueness`; high collinearity between `num_sessions` and `num_users` (`r = 0.929`).
- **Sanity check vs. deduplication:** A pre-deduplication baseline check reached **1.00 accuracy** on 340 test rows, flagged as likely leakage/optimism from duplicates and grouped counts. Deduplicating to Core 4 yields `supervised_core4_dedup.csv` (**1,656 records** in the Core 4 run).

## Package Inventory

| File / Folder | Role |
| :--- | :--- |
| `02_preprocessing_and_models.ipynb` | Exploratory notebook for preprocessing and baseline modeling |
| `dedup_core4.py` | Deduplicates records and builds the Core 4 feature view |
| `verify_core4.py` | Checks Core 4 dataset integrity and consistency |
| `run_experiments_core4.py` | Runs Core 4 baseline experiments |
| `demo_core4.py`, `demo_sample.csv` | Lightweight local demonstration script and sample input |
| `rf_core4_dedup.joblib`, `lr_core4_dedup.joblib` | Frozen Random Forest and Logistic Regression models on deduplicated Core 4 data |
| `rf_core4_pipeline.joblib`, `lr_core4_pipeline.joblib` | Serialized pipeline variants |
| `supervised_dataset.csv`, `supervised_core4_clean.csv`, `supervised_core4_dedup.csv` | Source and Core 4 tabular datasets |
| `supervised_call_graphs.json` | Call-graph metadata for the supervised subset |
| `remaining_behavior_ext.csv` | Auxiliary/remaining behavior export |
| `remaining_call_graphs.json` | Auxiliary call-graph export (**91.48 MB** — see size warning below) |
| `artifacts_check.json`, `dedup_summary.json`, `experiments_dedup_summary.json`, `eda_summary_check.md` | Verification summaries and audit outputs |
| `mcp_demo_pilot/pilot_gateway_demo.py` | Local policy-gated MCP gateway runner |
| `mcp_demo_pilot/policy.json` | Allowlist and validation rules |
| `mcp_demo_pilot/pilot_audit_log.csv` | Fresh audit log from local pilot execution |
| `mcp_demo_pilot/mcp_pilot_dashboard.html` | Static browser summary of verified pilot scenarios (not a live `.joblib` runner) |

## Local Execution Order

Run from `experiments/core4_pilot_demo` inside an activated virtual environment:

```bash
python verify_core4.py
python demo_core4.py
python mcp_demo_pilot/pilot_gateway_demo.py