from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from preprocessing import X_train, y_train
from feature_engineering import add_engineered_features


RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Prepare training data
data = add_engineered_features(X_train)

# Select numerical features
numerical_data = data.select_dtypes(include="number").copy()

# Encode target for correlation analysis
numerical_data["classification"] = y_train.map({
    "normal": 0,
    "outlier": 1
})

# Selected features for Experiment 9
selected_features = [
    "inter_api_access_duration(sec)",
    "api_access_uniqueness",
    "sequence_length(count)",
    "vsession_duration(sec)"
]

# Calculate correlation matrices
spearman_corr = numerical_data.corr(method="spearman")
pearson_corr = numerical_data.corr(method="pearson")

selected_spearman = spearman_corr.loc[
    selected_features, selected_features
]

selected_pearson = pearson_corr.loc[
    selected_features, selected_features
]

# Save correlation matrices
spearman_corr.to_csv(RESULTS_DIR / "correlation_matrix.csv")
pearson_corr.to_csv(RESULTS_DIR / "pearson_matrix.csv")

selected_spearman.to_csv(
    RESULTS_DIR / "selected_spearman.csv"
)

selected_pearson.to_csv(
    RESULTS_DIR / "selected_pearson.csv"
)

# Display results
print("\n--- Selected Features Spearman Correlation ---")
print(selected_spearman.round(3).to_string())

print("\n--- Selected Features Pearson Correlation ---")
print(selected_pearson.round(3).to_string())

print("\n--- Target Correlation ---")
print(
    spearman_corr["classification"]
    .drop("classification")
    .sort_values(ascending=False)
    .round(3)
)

# Create correlation heatmap
plt.figure(figsize=(14, 10))

sns.heatmap(
    spearman_corr,
    annot=True,
    fmt=".3f",
    cmap="RdBu",
    center=0,
    vmin=-1,
    vmax=1
)

plt.title("Spearman Correlation Matrix - API Training Dataset")
plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "correlation_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nCorrelation analysis completed successfully.")