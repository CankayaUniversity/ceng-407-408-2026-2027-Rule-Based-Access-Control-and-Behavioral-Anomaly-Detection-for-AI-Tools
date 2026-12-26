from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from preprocessing import df, X_train, y_train

# Results directory
RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Plot style
sns.set_theme(style="whitegrid")

# Select numerical features
numerical_features = X_train.select_dtypes(
    include="number"
).columns.tolist()

# Calculate descriptive statistics
statistics = X_train[numerical_features].describe().T

statistics = statistics[
    ["count", "mean", "std", "min", "50%", "max"]
]

statistics = statistics.rename(columns={
    "count": "Count",
    "mean": "Mean",
    "std": "Standard Deviation",
    "min": "Minimum",
    "50%": "Median",
    "max": "Maximum"
})

# Save statistics
statistics.to_csv(
    RESULTS_DIR / "descriptive_statistics.csv"
)

print("\n--- Descriptive Statistics ---")
print(statistics.round(6).to_string())

# Class distribution after data cleaning
class_counts = df["classification"].value_counts()

plt.figure(figsize=(7, 5))

ax = sns.barplot(
    x=class_counts.index,
    y=class_counts.values,
    hue=class_counts.index,
    palette=["#3976A8", "#C65D4B"],
    legend=False
)

for i, count in enumerate(class_counts):
    percentage = count / len(df) * 100

    ax.text(
        i,
        count + 15,
        f"{count} ({percentage:.2f}%)",
        ha="center",
        fontsize=11
    )

plt.title("Class Distribution After Data Cleaning")
plt.xlabel("Classification")
plt.ylabel("Number of Records")
plt.ylim(0, max(class_counts) * 1.15)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "class_distribution.png",
    dpi=300
)

plt.close()

print("\nClass distribution chart saved successfully.")

# Prepare training data for feature distribution analysis
train_data = X_train.copy()
train_data["classification"] = y_train

selected_features = {
    "sequence_length(count)": "Sequence Length",
    "api_access_uniqueness": "API Access Uniqueness",
    "inter_api_access_duration(sec)": "Average Request Interval (sec)",
    "vsession_duration(sec)": "Session Duration (sec)"
}

# Create feature distribution plots
fig, axes = plt.subplots(2, 2, figsize=(13, 10))

for ax, (feature, title) in zip(
    axes.flatten(), selected_features.items()
):
    sns.boxplot(
        data=train_data,
        x="classification",
        y=feature,
        hue="classification",
        order=["normal", "outlier"],
        hue_order=["normal", "outlier"],
        palette=["#3976A8", "#C65D4B"],
        legend=False,
        ax=ax
    )

    ax.set_yscale("log")
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Value (log scale)")

plt.suptitle(
    "Feature Distributions by Classification",
    fontsize=16,
    fontweight="bold"
)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "feature_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# Compare feature medians by class
class_medians = train_data.groupby(
    "classification"
)[list(selected_features)].median().T

class_medians.to_csv(
    RESULTS_DIR / "class_feature_medians.csv"
)

print("\n--- Feature Medians by Classification ---")
print(class_medians.round(6).to_string())

print("\nFeature distribution charts saved successfully.")