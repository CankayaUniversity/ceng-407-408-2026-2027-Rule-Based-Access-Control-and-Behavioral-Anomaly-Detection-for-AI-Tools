from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

BASE_DIR = Path(__file__).resolve().parent

CSV_COLS = [
    "inter_api_access_duration(sec)",
    "api_access_uniqueness",
    "sequence_length(count)",
    "vsession_duration_sec",
]

MODEL_COLS = [
    "inter_api_access_duration(sec)",
    "api_access_uniqueness",
    "sequence_length(count)",
    "vsession_duration(min)",
]


def to_model_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "vsession_duration(min)" not in out.columns:
        out["vsession_duration(min)"] = (
            pd.to_numeric(out["vsession_duration_sec"], errors="coerce") / 60.0
        )
    return out[MODEL_COLS]


clean_df = pd.read_csv(BASE_DIR / "supervised_core4_clean.csv")
demo_df = pd.read_csv(BASE_DIR / "demo_sample.csv")

assert list(clean_df.columns) == CSV_COLS + ["target"], (
    f"Beklenmeyen kolonlar: {list(clean_df.columns)}"
)

rf_model = joblib.load(BASE_DIR / "rf_core4_pipeline.joblib")
lr_model = joblib.load(BASE_DIR / "lr_core4_pipeline.joblib")

X_demo = to_model_frame(demo_df)
y_demo = demo_df["target"].astype(int)

model_metrics = {}
for label, model in [("rf", rf_model), ("lr", lr_model)]:
    preds = model.predict(X_demo)
    probs = model.predict_proba(X_demo)[:, 1]
    feature_names = list(getattr(model, "feature_names_in_", MODEL_COLS))
    assert feature_names == MODEL_COLS, (
        f"{label} feature sırası uyuşmuyor: {feature_names}"
    )
    model_metrics[label] = {
        "accuracy": round(float(accuracy_score(y_demo, preds)), 4),
        "f1": round(float(f1_score(y_demo, preds)), 4),
        "roc_auc": round(float(roc_auc_score(y_demo, probs)), 4),
        "errors": int((preds != y_demo).sum()),
    }

report = {
    "clean_shape": list(clean_df.shape),
    "clean_target_counts": {
        str(k): int(v) for k, v in clean_df["target"].value_counts().to_dict().items()
    },
    "clean_nan_total": int(clean_df.isna().sum().sum()),
    "clean_exact_duplicates": int(clean_df.duplicated().sum()),
    "clean_feature_duplicates": int(clean_df.duplicated(subset=CSV_COLS).sum()),
    "demo_shape": list(demo_df.shape),
    "demo_metrics": model_metrics,
}

out_path = BASE_DIR / "artifacts_check.json"
out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))