from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
SRC_CSV = BASE_DIR / "supervised_core4_clean.csv"
OUT_CSV = BASE_DIR / "supervised_core4_dedup.csv"
OUT_JSON = BASE_DIR / "dedup_summary.json"

df = pd.read_csv(SRC_CSV)
before_rows = len(df)
before_counts = df["target"].value_counts().to_dict()

dedup_df = df.drop_duplicates().reset_index(drop=True)
after_rows = len(dedup_df)
after_counts = dedup_df["target"].value_counts().to_dict()

dedup_df.to_csv(OUT_CSV, index=False)

summary = {
    "source_rows": before_rows,
    "removed_exact_duplicates": before_rows - after_rows,
    "dedup_rows": after_rows,
    "target_before": {str(k): int(v) for k, v in before_counts.items()},
    "target_after": {str(k): int(v) for k, v in after_counts.items()},
    "remaining_duplicates": int(dedup_df.duplicated().sum()),
}

OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))