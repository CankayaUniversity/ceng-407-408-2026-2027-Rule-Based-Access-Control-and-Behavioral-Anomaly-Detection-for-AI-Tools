from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "supervised_core4_dedup.csv")

df["vsession_duration(min)"] = df["vsession_duration_sec"] / 60.0
core4 = [
    "inter_api_access_duration(sec)",
    "api_access_uniqueness",
    "sequence_length(count)",
    "vsession_duration(min)",
]
X = df[core4].copy()
y = df["target"].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

rf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42))

def eval_model(name, model):
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]
    return {
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "precision": round(float(precision_score(y_test, preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, preds, zero_division=0)), 4),
        "f1": round(float(f1_score(y_test, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
    }

test_metrics = {
    "RF_dedup_fresh": eval_model("RF", rf),
    "LR_dedup_fresh": eval_model("LR", lr),
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
ablation = {}
subsets = {"all_core4": core4} | {f"drop_{col}": [c for c in core4 if c != col] for col in core4}

for label, cols in subsets.items():
    accs, f1s = [], []
    for tr_idx, va_idx in cv.split(X[cols], y):
        m = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
        m.fit(X[cols].iloc[tr_idx], y.iloc[tr_idx])
        p = m.predict(X[cols].iloc[va_idx])
        accs.append(accuracy_score(y.iloc[va_idx], p))
        f1s.append(f1_score(y.iloc[va_idx], p, zero_division=0))
    ablation[label] = {
        "cv_acc_mean": round(float(sum(accs) / len(accs)), 4),
        "cv_f1_mean": round(float(sum(f1s) / len(f1s)), 4),
    }

joblib.dump(rf, BASE_DIR / "rf_core4_dedup.joblib")
joblib.dump(lr, BASE_DIR / "lr_core4_dedup.joblib")

out = {"rows": len(df), "test_metrics": test_metrics, "ablation_5fold_cv": ablation}
(BASE_DIR / "experiments_dedup_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))