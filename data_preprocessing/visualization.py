from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load experiment results
RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"

df = pd.read_csv(RESULTS_DIR / "experiment_results.csv")

# Set plot style
sns.set_theme(style="whitegrid")

# Select performance metrics
metrics = ["Accuracy", "Precision", "Recall", "F1-score"]

plot_data = df[metrics] * 100

plot_data.index = [
    f"Exp {i}" for i in range(1, len(df) + 1)
]

# Create performance heatmap
plt.figure(figsize=(10, 8))

sns.heatmap(
    plot_data,
    annot=True,
    fmt=".3f",
    cmap="Blues",
    linewidths=0.5,
    vmin=93,
    vmax=100,
    cbar_kws={"label": "Performance (%)"}
)

plt.title(
    "Random Forest Experiment Comparison\n"
    "5-Fold Cross-Validation",
    fontsize=15,
    fontweight="bold",
    pad=20
)

plt.xlabel("Evaluation Metrics")
plt.ylabel("Experiments")
plt.yticks(rotation=0)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "performance_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# Feature Importance - Experiment 9
importance_df = pd.read_csv(
    RESULTS_DIR / "feature_importance.csv"
)

exp9 = importance_df[
    importance_df["Experiment"] == "Exp 9 - Original Features"
].copy()

exp9 = exp9.sort_values("Importance", ascending=False)

plt.figure(figsize=(10, 5))

ax = sns.barplot(
    data=exp9,
    x="Importance",
    y="Feature",
    color="#3976A8"
)

ax.bar_label(ax.containers[0], fmt="%.4f", padding=5)

plt.title("Random Forest Feature Importance - Experiment 9")
plt.xlabel("Feature Importance")
plt.ylabel("")
plt.xlim(0, exp9["Importance"].max() * 1.2)

plt.tight_layout()
plt.savefig(RESULTS_DIR / "feature_importance.png", dpi=300)
plt.close()

# Ablation Study
ablation = pd.read_csv(
    RESULTS_DIR / "ablation_study_results.csv",
    keep_default_na=False
)

ablation = ablation.iloc[1:].copy()

ablation["Accuracy Loss"] = -ablation["Accuracy Change (pp)"]

plt.figure(figsize=(10, 5))

ax = sns.barplot(
    data=ablation,
    x="Accuracy Loss",
    y="Removed Feature",
    color="#C65D4B"
)

ax.bar_label(ax.containers[0], fmt="%.4f", padding=5)

plt.title("Impact of Feature Removal on Model Accuracy")
plt.xlabel("Accuracy Loss (Percentage Points)")
plt.ylabel("Removed Feature")
plt.xlim(0, ablation["Accuracy Loss"].max() * 1.2)

plt.tight_layout()
plt.savefig(RESULTS_DIR / "ablation_study.png", dpi=300)
plt.close()

# Model Comparison
cv_results = pd.read_csv(
    RESULTS_DIR / "model_comparison_results.csv"
)

test_results = pd.read_csv(
    RESULTS_DIR / "api_test_results.csv"
)

comparison = cv_results[["Model", "Accuracy"]].merge(
    test_results[["Model", "Accuracy"]],
    on="Model",
    suffixes=("_CV", "_Test")
)

comparison = comparison.set_index("Model") * 100
comparison.columns = ["5-Fold Cross-Validation", "API Test"]

ax = comparison.plot(
    kind="bar",
    figsize=(10, 6),
    color=["#3976A8", "#54A58A"],
    width=0.7
)

for container in ax.containers:
    ax.bar_label(container, fmt="%.2f", padding=3)

plt.title("Model Accuracy Comparison")
plt.ylabel("Accuracy (%)")
plt.xlabel("")
plt.ylim(97, 100.5)
plt.xticks(rotation=0)
plt.legend(loc="lower right")

plt.tight_layout()
plt.savefig(RESULTS_DIR / "model_comparison.png", dpi=300)
plt.close()

print("All visualizations saved successfully.")