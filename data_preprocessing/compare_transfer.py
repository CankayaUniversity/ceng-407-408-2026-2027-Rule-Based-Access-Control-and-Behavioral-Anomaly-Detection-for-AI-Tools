from pathlib import Path
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier

from preprocessing import X_train, y_train
from feature_engineering import add_engineered_features

BASE_DIR = Path(__file__).resolve().parent

# Apply feature engineering
train_data = add_engineered_features(X_train)

# Experiment 8 features
features_exp8 = [
    "calls_per_session",
    "num_unique_apis",
    "inter_api_access_duration(sec)",
    "vsession_duration(min)"
]

# Train Experiment 8 using API data only
model_exp8 = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1
)

model_exp8.fit(train_data[features_exp8], y_train)

# Load previously trained Experiment 10
model_exp10 = joblib.load(
    BASE_DIR / "models" / "random_forest.joblib"
)

# Load MCP pilot features
mcp = pd.read_csv(
    BASE_DIR / "mcp_pilot" / "logs"
    / "pilot_session_features.csv"
)

# Map MCP features to API features
mapped = mcp.rename(columns={
    "num_unique_tools": "num_unique_apis",
    "tool_uniqueness": "api_access_uniqueness",
    "avg_request_interval_sec": "inter_api_access_duration(sec)",
    "session_duration_min": "vsession_duration(min)"
})

# Compare predictions
results = mcp[[
    "scenario",
    "calls_per_session",
    "num_unique_tools",
    "tool_uniqueness"
]].copy()

for name, model in [
    ("Exp8", model_exp8),
    ("Exp10", model_exp10)
]:
    X_mcp = mapped[list(model.feature_names_in_)]

    results[f"{name}_prediction"] = model.predict(X_mcp)

    outlier_index = list(model.classes_).index("outlier")

    results[f"{name}_probability"] = (
        model.predict_proba(X_mcp)[:, outlier_index]
    )

print("\n--- MCP Transfer Comparison ---")
print(results.to_string(index=False))

# Save comparison results
results.to_csv(
    BASE_DIR / "results" / "transfer_comparison.csv",
    index=False
)

print("\nComparison saved successfully.")