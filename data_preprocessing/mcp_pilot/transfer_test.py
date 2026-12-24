from pathlib import Path
import pandas as pd
import joblib

BASE_DIR = Path(__file__).resolve().parent

# Load trained Random Forest
model = joblib.load(
    BASE_DIR.parent / "models" / "random_forest.joblib"
)

# Load MCP session features
df = pd.read_csv(
    BASE_DIR / "logs" / "pilot_session_features.csv"
)

# Map MCP features to API feature names
X_mcp = df.rename(columns={
    "tool_uniqueness": "api_access_uniqueness",
    "avg_request_interval_sec": "inter_api_access_duration(sec)",
    "session_duration_min": "vsession_duration(min)"
})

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
print("\n--- MCP Pilot Transfer Results ---")
print(df.to_string(index=False))

# Save predictions
df.to_csv(
    BASE_DIR / "logs" / "pilot_predictions.csv",
    index=False
)

print("\nPredictions saved successfully.")