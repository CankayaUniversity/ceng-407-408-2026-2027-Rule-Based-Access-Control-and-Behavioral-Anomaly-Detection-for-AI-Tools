from pathlib import Path
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from preprocessing import X_train, y_train


RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Experiment 9 features
features = [
    "inter_api_access_duration(sec)",
    "api_access_uniqueness",
    "sequence_length(count)",
    "vsession_duration(sec)"
]

# Define ablation experiments
experiments = {
    "Baseline - Exp 9": None,
    "Experiment A": "sequence_length(count)",
    "Experiment B": "api_access_uniqueness",
    "Experiment C": "inter_api_access_duration(sec)",
    "Experiment D": "vsession_duration(sec)"
}

# Cross-validation configuration
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

results = []

for name, removed_feature in experiments.items():

    print("\nRunning:", name)

    selected_features = [
        feature for feature in features
        if feature != removed_feature
    ]

    X = X_train[selected_features]

    scores = []
    fp_total = 0
    fn_total = 0

    for train_idx, val_idx in cv.split(X, y_train):

        X_fold_train = X.iloc[train_idx]
        X_fold_val = X.iloc[val_idx]

        y_fold_train = y_train.iloc[train_idx]
        y_fold_val = y_train.iloc[val_idx]

        model = RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            n_jobs=-1
        )

        model.fit(X_fold_train, y_fold_train)

        predictions = model.predict(X_fold_val)

        scores.append({
            "Accuracy": accuracy_score(
                y_fold_val, predictions
            ),
            "Precision": precision_score(
                y_fold_val, predictions,
                pos_label="outlier",
                zero_division=0
            ),
            "Recall": recall_score(
                y_fold_val, predictions,
                pos_label="outlier",
                zero_division=0
            ),
            "F1-score": f1_score(
                y_fold_val, predictions,
                pos_label="outlier",
                zero_division=0
            )
        })

        tn, fp, fn, tp = confusion_matrix(
            y_fold_val,
            predictions,
            labels=["normal", "outlier"]
        ).ravel()

        fp_total += fp
        fn_total += fn

    scores_df = pd.DataFrame(scores)

    results.append({
        "Experiment": name,
        "Removed Feature": removed_feature or "None",
        "Accuracy": scores_df["Accuracy"].mean(),
        "Precision": scores_df["Precision"].mean(),
        "Recall": scores_df["Recall"].mean(),
        "F1-score": scores_df["F1-score"].mean(),
        "FP": fp_total,
        "FN": fn_total
    })

results_df = pd.DataFrame(results)

# Calculate accuracy change in percentage points
baseline_accuracy = results_df.iloc[0]["Accuracy"]

results_df["Accuracy Change (pp)"] = (
    results_df["Accuracy"] - baseline_accuracy
) * 100

# Save results
results_df.to_csv(
    RESULTS_DIR / "ablation_study_results.csv",
    index=False
)

print("\n--- Ablation Study Results ---")
print(results_df.round(5).to_string(index=False))

print("\nAblation study completed successfully.")