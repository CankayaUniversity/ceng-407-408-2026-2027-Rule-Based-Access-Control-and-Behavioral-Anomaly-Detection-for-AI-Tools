# Quick EDA & Eligibility Check

**Dataset:** API Access Behaviour Anomaly Dataset (Kaggle)  
**Files:** `supervised_dataset.csv` (`1699 × 12`), `remaining_behavior_ext.csv` (`34423 × 13`)

## Initial Findings (Preliminary)
- **Missing values:** `inter_api_access_duration(sec)` and `api_access_uniqueness` have 4 missing values each in the supervised file (to be re-verified in the notebook).
- **Redundant / grouped features:** `num_sessions` and `num_users` show high correlation (`~0.929`). Aggregate counts do not map directly to single MCP sessions.
- **Session unit constraint:** `num_sessions == 1` rows need to be checked explicitly before deciding whether single-session transfer evaluation is valid.
- **Prototype warning:** An early Random Forest baseline reached optimistic test accuracy on the initial split, which may reflect grouped/session-level features rather than true anomaly generalization.

## Preprocessing Decisions (Pending Notebook Verification)
- Keep `classification` and `behavior_type` separate until label semantics are confirmed.
- Drop identifiers and non-comparable API-only fields before modeling.
- Fit all imputation/scaling strictly on the API training split (`80/20`, `random_state=42`).
- Compare **Random Forest** against **Logistic Regression** on the same split.