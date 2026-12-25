from pathlib import Path
import joblib
import numpy as np
import pandas as pd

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


rf_model = joblib.load(BASE_DIR / "rf_core4_pipeline.joblib")
lr_model = joblib.load(BASE_DIR / "lr_core4_pipeline.joblib")

shadow_cases = pd.DataFrame([
    {
        "case": "single_call_short",
        "inter_api_access_duration(sec)": 0.0,
        "api_access_uniqueness": 1.0,
        "sequence_length(count)": 1.0,
        "vsession_duration_sec": 1.0,
    },
    {
        "case": "normal_like",
        "inter_api_access_duration(sec)": 0.001,
        "api_access_uniqueness": 0.01,
        "sequence_length(count)": 20.0,
        "vsession_duration_sec": 12000.0,
    },
    {
        "case": "burst_high_seq",
        "inter_api_access_duration(sec)": 0.002,
        "api_access_uniqueness": 0.05,
        "sequence_length(count)": 600.0,
        "vsession_duration_sec": 6000.0,
    },
])

rows = []
for _, row in shadow_cases.iterrows():
    X_one = to_model_frame(pd.DataFrame([row[CSV_COLS].to_dict()]))
    rf_pred = int(rf_model.predict(X_one)[0])
    rf_prob = float(rf_model.predict_proba(X_one)[0, 1])
    lr_pred = int(lr_model.predict(X_one)[0])
    lr_prob = float(lr_model.predict_proba(X_one)[0, 1])
    rows.append({
        "case": row["case"],
        "rf_pred": rf_pred,
        "rf_prob": round(rf_prob, 4),
        "lr_pred": lr_pred,
        "lr_prob": round(lr_prob, 4),
    })

print(pd.DataFrame(rows).to_string(index=False))

demo_df = pd.read_csv(BASE_DIR / "demo_sample.csv")
X_demo = to_model_frame(demo_df)
rf_probs = rf_model.predict_proba(X_demo)[:, 1]
lr_probs = lr_model.predict_proba(X_demo)[:, 1]
print(f"\ndemo_sample mean prob -> RF: {np.mean(rf_probs):.4f}, LR: {np.mean(lr_probs):.4f}")