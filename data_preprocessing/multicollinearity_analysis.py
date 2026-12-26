from pathlib import Path
import pandas as pd
from sklearn.linear_model import LinearRegression

from preprocessing import X_train
from feature_engineering import add_engineered_features


RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

data = add_engineered_features(X_train)

# Define feature sets
feature_sets = {
    "Exp 9": [
        "inter_api_access_duration(sec)",
        "api_access_uniqueness",
        "sequence_length(count)",
        "vsession_duration(sec)"
    ],

    "Exp 10": [
        "calls_per_session",
        "api_access_uniqueness",
        "inter_api_access_duration(sec)",
        "vsession_duration(sec)"
    ],

    "All Original Numerical Features": [
        "inter_api_access_duration(sec)",
        "api_access_uniqueness",
        "sequence_length(count)",
        "vsession_duration(sec)",
        "num_sessions",
        "num_users",
        "num_unique_apis"
    ]
}

results = []

# Calculate VIF for each feature
for group, features in feature_sets.items():

    for feature in features:

        X = data[features].drop(columns=[feature])
        y = data[feature]

        model = LinearRegression()
        model.fit(X, y)

        r_squared = model.score(X, y)

        vif = 1 / (1 - r_squared)

        results.append({
            "Feature Set": group,
            "Feature": feature,
            "R_squared": r_squared,
            "VIF": vif
        })

results_df = pd.DataFrame(results)

# Save results
results_df.to_csv(
    RESULTS_DIR / "vif_results.csv",
    index=False
)

print("\n--- Multicollinearity Analysis (VIF) ---")
print(results_df.round(4).to_string(index=False))

print("\nVIF analysis completed successfully.")