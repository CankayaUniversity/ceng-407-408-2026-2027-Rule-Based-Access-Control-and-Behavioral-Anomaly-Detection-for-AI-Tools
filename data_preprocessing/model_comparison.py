from pathlib import Path
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from preprocessing import X_train, X_test, y_train, y_test
from feature_engineering import add_engineered_features


RESULTS_DIR = Path(__file__).resolve().parent / "results" / "v2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

train_data = add_engineered_features(X_train)
test_data = add_engineered_features(X_test)

# Feature combinations
exp9 = [
    "inter_api_access_duration(sec)",
    "api_access_uniqueness",
    "sequence_length(count)",
    "vsession_duration(sec)"
]

exp10 = [
    "calls_per_session",
    "api_access_uniqueness",
    "inter_api_access_duration(sec)",
    "vsession_duration(sec)"
]

# Define models
models = {
    "Exp 9 - Random Forest": (
        RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            n_jobs=-1
        ),
        exp9
    ),

    "Logistic Regression": (
        make_pipeline(
            StandardScaler(),
            LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        ),
        exp9
    ),

    "Exp 10 - Random Forest": (
        RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            n_jobs=-1
        ),
        exp10
    )
}

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


def calculate_metrics(y_true, predictions):

    return {
        "Accuracy": accuracy_score(y_true, predictions),
        "Precision": precision_score(
            y_true, predictions,
            pos_label="outlier",
            zero_division=0
        ),
        "Recall": recall_score(
            y_true, predictions,
            pos_label="outlier",
            zero_division=0
        ),
        "F1-score": f1_score(
            y_true, predictions,
            pos_label="outlier",
            zero_division=0
        )
    }


cv_results = []
test_results = []

for name, (model, features) in models.items():

    print("\nRunning:", name)

    X = train_data[features]
    scores = []

    fp_total = 0
    fn_total = 0

    # Cross-validation
    for train_idx, val_idx in cv.split(X, y_train):

        model.fit(
            X.iloc[train_idx],
            y_train.iloc[train_idx]
        )

        predictions = model.predict(X.iloc[val_idx])

        y_val = y_train.iloc[val_idx]

        scores.append(
            calculate_metrics(y_val, predictions)
        )

        tn, fp, fn, tp = confusion_matrix(
            y_val,
            predictions,
            labels=["normal", "outlier"]
        ).ravel()

        fp_total += fp
        fn_total += fn

    scores_df = pd.DataFrame(scores)

    cv_results.append({
        "Model": name,
        **scores_df.mean().to_dict(),
        "FP": fp_total,
        "FN": fn_total
    })

    # API test evaluation
    model.fit(X, y_train)

    test_predictions = model.predict(
        test_data[features]
    )

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        test_predictions,
        labels=["normal", "outlier"]
    ).ravel()

    test_results.append({
        "Model": name,
        **calculate_metrics(y_test, test_predictions),
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp
    })


cv_df = pd.DataFrame(cv_results)
test_df = pd.DataFrame(test_results)

cv_df.to_csv(
    RESULTS_DIR / "model_comparison_results.csv",
    index=False
)

test_df.to_csv(
    RESULTS_DIR / "api_test_results.csv",
    index=False
)

print("\n--- Cross-Validation Results ---")
print(cv_df.round(5).to_string(index=False))

print("\n--- API Test Results ---")
print(test_df.round(5).to_string(index=False))