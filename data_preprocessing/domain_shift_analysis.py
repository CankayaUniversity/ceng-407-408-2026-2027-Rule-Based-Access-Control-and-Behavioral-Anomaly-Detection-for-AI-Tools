from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from preprocessing import X_train

# Define directories
BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Load MCP pilot features
mcp = pd.read_csv(
    BASE_DIR / "mcp_pilot" / "logs"
    / "pilot_session_features_v2.csv"
)

# Define API and MCP feature mappings
feature_mapping = {
    "Sequence Length": (
        "sequence_length(count)",
        "calls_per_session"
    ),
    "API Access Uniqueness": (
        "api_access_uniqueness",
        "tool_uniqueness"
    ),
    "Average Request Interval (sec)": (
        "inter_api_access_duration(sec)",
        "avg_request_interval_sec"
    ),
    "Session Duration (sec)": (
        "vsession_duration(sec)",
        "session_duration_sec"
    )
}

results = []

# Compare feature distributions
for name, (api_col, mcp_col) in feature_mapping.items():

    api_values = X_train[api_col]
    mcp_values = mcp[mcp_col]

    outside_range = (
        (mcp_values < api_values.min()) |
        (mcp_values > api_values.max())
    ).sum()

    results.append({
        "Feature": name,
        "API Min": api_values.min(),
        "API Median": api_values.median(),
        "API Max": api_values.max(),
        "MCP Min": mcp_values.min(),
        "MCP Median": mcp_values.median(),
        "MCP Max": mcp_values.max(),
        "Outside API Range": outside_range
    })

comparison = pd.DataFrame(results)

# Save comparison results
comparison.to_csv(
    RESULTS_DIR / "domain_shift_analysis.csv",
    index=False
)

print("\n--- Domain Shift Analysis ---")
print(comparison.round(6).to_string(index=False))

# Visualize API and MCP feature distributions
sns.set_theme(style="whitegrid")

fig, axes = plt.subplots(2, 2, figsize=(13, 10))

for ax, (name, (api_col, mcp_col)) in zip(
    axes.flatten(), feature_mapping.items()
):

    plot_data = pd.DataFrame({
        "Value": pd.concat(
            [X_train[api_col], mcp[mcp_col]],
            ignore_index=True
        ),
        "Domain": (
            ["API"] * len(X_train) +
            ["MCP"] * len(mcp)
        )
    })

    sns.boxplot(
        data=plot_data,
        x="Domain",
        y="Value",
        hue="Domain",
        palette=["#3976A8", "#C65D4B"],
        legend=False,
        ax=ax
    )

    # Display individual MCP observations
    ax.scatter(
        [1] * len(mcp),
        mcp[mcp_col],
        color="black",
        s=30,
        zorder=5
    )

    ax.set_yscale("log")
    ax.set_title(name, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Value (log scale)")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["API (n=1339)", "MCP (n=6)"])

plt.suptitle(
    "Domain Shift Analysis: API vs MCP",
    fontsize=16,
    fontweight="bold"
)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "domain_shift.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nDomain shift visualization saved successfully.")