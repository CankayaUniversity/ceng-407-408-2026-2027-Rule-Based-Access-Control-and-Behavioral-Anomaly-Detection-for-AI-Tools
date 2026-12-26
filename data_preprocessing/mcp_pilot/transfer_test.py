from pathlib import Path
import pandas as pd
import joblib

BASE_DIR = Path(__file__).resolve().parent

# Load trained Experiment 9 Random Forest
model = joblib.load(
    BASE_DIR.parent / "models" / "exp9_seconds.joblib"
)

# Load MCP session features in seconds
df = pd.read_csv(
    BASE_DIR / "logs" / "pilot_session_features_v2.csv"
)

# Map MCP features to API feature names
X_mcp = df.rename(columns={
    "tool_uniqueness": "api_access_uniqueness",
    "avg_request_interval_sec": "inter_api_access_duration(sec)",
    "session_duration_sec": "vsession_duration(sec)",
    "calls_per_session": "sequence_length(count)"
}).copy()

# Select features in training order
X_mcp = X_mcp[list(model.feature_names_in_)]

# Predict without retraining
df["prediction"] = model.predict(X_mcp)

# Get outlier probability
outlier_index = list(model.classes_).index("outlier")

df["outlier_probability"] = model.predict_proba(
    X_mcp
)[:, outlier_index]

# Display results
print("\n--- MCP Pilot Transfer Results - Exp 9 ---")
print(df.to_string(index=False))

# Prediction distribution
print("\nPrediction Distribution:")
print(df["prediction"].value_counts())

# Save predictions
df.to_csv(
    BASE_DIR / "logs" / "pilot_predictions_v2.csv",
    index=False
)

print("\nPredictions saved successfully.")