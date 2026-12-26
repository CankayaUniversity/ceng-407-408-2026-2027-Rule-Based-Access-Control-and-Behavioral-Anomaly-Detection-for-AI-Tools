from pathlib import Path

import pandas as pd

from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from preprocessing import X_train, y_train, preprocessor
from feature_engineering import add_engineered_features


# Create results directory
RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# Prepare feature sets
data = add_engineered_features(X_train)

original_features = X_train.columns.tolist()

reduced_features = [
    col for col in original_features
    if col not in ["num_users", "num_sessions"]
]

time_features = [
    "inter_api_access_duration(sec)",
    "vsession_duration(sec)"
]


# Define experiments
experiments = {
    "Exp 1 - Baseline": original_features,

    "Exp 2 - Reduced": reduced_features,

    "Exp 3 - Reduced + Engineered":
        reduced_features + ["calls_per_session"],

    "Exp 4 - Baseline + Engineered":
        original_features + ["calls_per_session"],

    "Exp 5 - MCP Candidates": [
        "calls_per_session",
        "api_access_uniqueness"
    ],

    "Exp 6 - Uniqueness Only": [
        "api_access_uniqueness"
    ],

    "Exp 7 - Original Candidates": time_features + [
        "sequence_length(count)",
        "num_unique_apis"
    ],

    "Exp 8 - Session Calls": time_features + [
        "calls_per_session",
        "num_unique_apis"
    ],

      "Exp 9 - Original Features": [
        "inter_api_access_duration(sec)",
        "api_access_uniqueness",
        "sequence_length(count)",
        "vsession_duration(sec)"
    ],

    "Exp 10 - Engineered Features": [
        "calls_per_session",
        "api_access_uniqueness",
        "inter_api_access_duration(sec)",
        "vsession_duration(sec)"
    ],

    "Exp 11 - Request Interval": [
        "calls_per_session",
        "api_access_uniqueness",
        "inter_api_access_duration(sec)"
    ],

    "Exp 12 - Session Duration": [
        "calls_per_session",
        "api_access_uniqueness",
        "vsession_duration(sec)"
    ]
}


# Define cross-validation
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


# Create Random Forest model
def create_model(features):

    rf = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    )

    if "ip_type" in features:
        return Pipeline([
            ("preprocessing", clone(preprocessor)),
            ("classifier", rf)
        ])

    return rf


results = []
importance_results = []
fold_results = []


# Run all experiments
for name, features in experiments.items():

    print("\nRunning:", name)

    X = data[features]

    scores = []

    tn_total = 0
    fp_total = 0
    fn_total = 0
    tp_total = 0

    for fold, (train_idx, val_idx) in enumerate(
        cv.split(X, y_train), start=1
    ):

        X_fold_train = X.iloc[train_idx]
        X_fold_val = X.iloc[val_idx]

        y_fold_train = y_train.iloc[train_idx]
        y_fold_val = y_train.iloc[val_idx]

        model = create_model(features)

        model.fit(X_fold_train, y_fold_train)

        predictions = model.predict(X_fold_val)

        # Calculate evaluation metrics
        metrics = {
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
        }

        scores.append(metrics)

        fold_results.append({
            "Experiment": name,
            "Fold": fold,
            **metrics
        })

        # Calculate confusion matrix
        tn, fp, fn, tp = confusion_matrix(
            y_fold_val,
            predictions,
            labels=["normal", "outlier"]
        ).ravel()

        tn_total += tn
        fp_total += fp
        fn_total += fn
        tp_total += tp

    scores_df = pd.DataFrame(scores)

    # Store experiment results
    results.append({
        "Experiment": name,
        "Accuracy": scores_df["Accuracy"].mean(),
        "Precision": scores_df["Precision"].mean(),
        "Recall": scores_df["Recall"].mean(),
        "F1-score": scores_df["F1-score"].mean(),
        "Std": scores_df["Accuracy"].std(ddof=0),
        "TN": tn_total,
        "FP": fp_total,
        "FN": fn_total,
        "TP": tp_total
    })

    # Train on the full training set for feature importance
    model = create_model(features)

    model.fit(X, y_train)

    if isinstance(model, Pipeline):

        feature_names = model.named_steps[
            "preprocessing"
        ].get_feature_names_out()

        importance_values = model.named_steps[
            "classifier"
        ].feature_importances_

    else:
        feature_names = features
        importance_values = model.feature_importances_

    for feature, importance in zip(
        feature_names, importance_values
    ):
        importance_results.append({
            "Experiment": name,
            "Feature": feature,
            "Importance": importance
        })


# Convert results to DataFrames
results_df = pd.DataFrame(results)
importance_df = pd.DataFrame(importance_results)
fold_df = pd.DataFrame(fold_results)


# Save results
results_df.to_csv(
    RESULTS_DIR / "experiment_results.csv",
    index=False
)

importance_df.to_csv(
    RESULTS_DIR / "feature_importance.csv",
    index=False
)

fold_df.to_csv(
    RESULTS_DIR / "cross_validation_results.csv",
    index=False
)


# Display results
print("\n--- Final Experiment Comparison ---")

print(results_df.round(5).to_string(index=False))

print("\nResults saved successfully.")