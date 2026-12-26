from pathlib import Path
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier

from preprocessing import X_train, y_train
from feature_engineering import add_engineered_features

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Load previously trained Experiment 9
model_exp9 = joblib.load(
    BASE_DIR / "models" / "exp9_seconds.joblib"
)

# Apply feature engineering to API training data
train_data = add_engineered_features(X_train)

# Experiment 10 features
features_exp10 = [
    "calls_per_session",
    "api_access_uniqueness",
    "inter_api_access_duration(sec)",
    "vsession_duration(sec)"
]

# Train Experiment 10 using API data only
model_exp10 = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    n_jobs=-1
)

model_exp10.fit(train_data[features_exp10], y_train)

# Load MCP pilot features
mcp = pd.read_csv(
    BASE_DIR / "mcp_pilot" / "logs"
    / "pilot_session_features_v2.csv"
)

# Map MCP features to API features
mapped = mcp.rename(columns={
    "tool_uniqueness": "api_access_uniqueness",
    "avg_request_interval_sec": "inter_api_access_duration(sec)",
    "session_duration_sec": "vsession_duration(sec)"
}).copy()

# Use observed tool call count as a sequence length proxy
mapped["sequence_length(count)"] = mapped["calls_per_session"]

# Prepare comparison results
results = mcp[[
    "scenario",
    "calls_per_session",
    "num_unique_tools",
    "tool_uniqueness",
    "session_duration_sec",
    "avg_request_interval_sec"
]].copy()

# Compare predictions without MCP retraining
for name, model in [
    ("Exp9", model_exp9),
    ("Exp10", model_exp10)
]:
    X_mcp = mapped[list(model.feature_names_in_)]

    results[f"{name}_prediction"] = model.predict(X_mcp)

    outlier_index = list(model.classes_).index("outlier")

    results[f"{name}_probability"] = (
        model.predict_proba(X_mcp)[:, outlier_index]
    )

# Check prediction agreement
results["Agreement"] = (
    results["Exp9_prediction"] ==
    results["Exp10_prediction"]
)

print("\n--- MCP Transfer Comparison ---")
print(results.round(6).to_string(index=False))

print("\nTotal scenarios:", len(results))
print("Total tool calls:", results["calls_per_session"].sum())
print("Matching predictions:", results["Agreement"].sum())
print("Different predictions:", (~results["Agreement"]).sum())

# Save comparison results
results.to_csv(
    RESULTS_DIR / "transfer_comparison_exp9_exp10.csv",
    index=False
)

print("\nComparison saved successfully.")