from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load experiment results
RESULTS_DIR = Path(__file__).resolve().parent / "results"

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

plt.show()