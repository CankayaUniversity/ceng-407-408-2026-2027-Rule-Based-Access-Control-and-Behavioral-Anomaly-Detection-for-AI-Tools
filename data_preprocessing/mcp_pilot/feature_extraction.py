from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"

# Load pilot activity logs
logs = pd.read_csv(LOG_DIR / "pilot_activity_logs.csv")

session_features = []

# Extract features for each session
for session_id, session in logs.groupby("session_id"):

    session = session.sort_values("elapsed_seconds")

    scenario = session["scenario"].iloc[0]

    call_count = len(session)

    unique_tools = session["tool_name"].nunique()

    uniqueness = unique_tools / call_count

    duration_sec = (
        session["elapsed_seconds"].max()
        - session["elapsed_seconds"].min()
    )

    duration_min = duration_sec / 60

    avg_interval = session["elapsed_seconds"].diff().mean()

    session_features.append({
        "scenario": scenario,
        "session_id": session_id,
        "calls_per_session": call_count,
        "num_unique_tools": unique_tools,
        "tool_uniqueness": uniqueness,
        "session_duration_min": duration_min,
        "avg_request_interval_sec": avg_interval
    })

# Create feature dataset
features_df = pd.DataFrame(session_features)

features_df = features_df.sort_values("scenario")

# Save extracted features
features_df.to_csv(
    LOG_DIR / "pilot_session_features.csv",
    index=False
)

print("\n--- MCP Pilot Session Features ---")

print(
    features_df.drop(columns=["session_id"])
    .round(6)
    .to_string(index=False)
)