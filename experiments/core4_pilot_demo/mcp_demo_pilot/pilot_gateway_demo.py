from __future__ import annotations

import csv
import json
import math
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
POLICY = json.loads((BASE_DIR / "policy.json").read_text(encoding="utf-8"))
LOG_PATH = BASE_DIR / "pilot_audit_log.csv"

MODEL_PATH = BASE_DIR.parent / "rf_core4_dedup.joblib"
MODEL = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


def validate_and_execute(
    tool_name: str,
    args: dict[str, Any],
    call_count_in_session: int,
) -> tuple[str, str, int]:
    t0 = time.perf_counter()
    max_calls = POLICY["rate_limit"]["max_calls_per_session"]
    if call_count_in_session > max_calls:
        return "DENY", "RATE_LIMIT", int((time.perf_counter() - t0) * 1000)

    allowed = POLICY["allowed_tools"]
    if tool_name not in allowed:
        return "DENY", "TOOL_NOT_ALLOWED", int((time.perf_counter() - t0) * 1000)

    if tool_name == "add":
        a, b = args.get("a"), args.get("b")
        if not (
            isinstance(a, (int, float))
            and isinstance(b, (int, float))
            and not isinstance(a, bool)
            and not isinstance(b, bool)
            and math.isfinite(a)
            and math.isfinite(b)
            and abs(a) <= allowed["add"]["max_abs"]
            and abs(b) <= allowed["add"]["max_abs"]
        ):
            return "DENY", "INVALID_ARGS", int((time.perf_counter() - t0) * 1000)
        _ = a + b
    elif tool_name == "text_length":
        text = args.get("text")
        if not isinstance(text, str) or len(text) > allowed["text_length"]["max_len"]:
            return "DENY", "INVALID_ARGS", int((time.perf_counter() - t0) * 1000)
        _ = len(text)
    elif tool_name == "convert_temperature":
        val, unit = args.get("value"), args.get("unit")
        if not (
            isinstance(val, (int, float))
            and not isinstance(val, bool)
            and math.isfinite(val)
            and unit in allowed["convert_temperature"]["units"]
        ):
            return "DENY", "INVALID_ARGS", int((time.perf_counter() - t0) * 1000)
        _ = (val * 9 / 5 + 32) if unit == "C" else ((val - 32) * 5 / 9)

    return "ALLOW", "OK", int((time.perf_counter() - t0) * 1000)


def run_session(
    scenario: str,
    calls: list[tuple[str, dict[str, Any], float]],
) -> dict[str, Any]:
    session_id = str(uuid.uuid4())
    rows = []
    allowed_times: list[float] = []
    allowed_tools: list[str] = []
    allowed_count = 0

    for seq, (tool_name, args, rel_sec) in enumerate(calls, start=1):
        decision, reason, latency_ms = validate_and_execute(tool_name, args, seq)
        rows.append(
            {
                "session_id": session_id,
                "scenario": scenario,
                "seq": seq,
                "ts_utc": datetime.now(timezone.utc).isoformat(),
                "rel_sec": rel_sec,
                "tool": tool_name if tool_name in POLICY["allowed_tools"] else "UNKNOWN",
                "decision": decision,
                "reason": reason,
                "latency_ms": latency_ms,
            }
        )
        if decision == "ALLOW":
            allowed_count += 1
            allowed_times.append(rel_sec)
            allowed_tools.append(tool_name)

    write_header = not LOG_PATH.exists()
    with LOG_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        if write_header:
            writer.writeheader()
        writer.writerows(rows)

    # Session-level Core 4 (advisory only; does NOT feed back into dispatch)
    duration_sec = (
        (max(allowed_times) - min(allowed_times)) if len(allowed_times) >= 2 else 0.0
    )
    mean_interval = (
        (duration_sec / (allowed_count - 1)) if allowed_count >= 2 else 0.0
    )
    uniqueness = (len(set(allowed_tools)) / allowed_count) if allowed_count > 0 else 0.0

    advisory = "SKIPPED (denied)"
    prob: float | None = None

    if MODEL is not None and allowed_count > 0:
        session_features = {
            "inter_api_access_duration(sec)": mean_interval,
            "api_access_uniqueness": uniqueness,
            "sequence_length(count)": float(allowed_count),
            "vsession_duration(min)": duration_sec / 60.0,
            "vsession_duration_sec": duration_sec,
        }
        expected_cols = (
            list(MODEL.feature_names_in_)
            if hasattr(MODEL, "feature_names_in_")
            else [
                "inter_api_access_duration(sec)",
                "api_access_uniqueness",
                "sequence_length(count)",
                "vsession_duration(min)",
            ]
        )
        X_session = pd.DataFrame([{col: session_features[col] for col in expected_cols}])
        prob = float(MODEL.predict_proba(X_session)[0, 1])
        advisory = "Anomalous (advisory)" if prob >= 0.5 else "Normal (advisory)"

    return {
        "scenario": scenario,
        "allowed_calls": allowed_count,
        "duration_min": round(duration_sec / 60.0, 6),
        "advisory": advisory,
        "outlier_prob": None if prob is None else round(prob, 4),
    }


if __name__ == "__main__":
    if LOG_PATH.exists():
        LOG_PATH.unlink()

    scenarios = {
        "permitted_normal": [
            ("add", {"a": 2, "b": 3}, 0.0),
            ("text_length", {"text": "hello"}, 2.0),
            ("convert_temperature", {"value": 20, "unit": "C"}, 4.0),
        ],
        "unauthorized_tool": [
            ("read_secret_file", {"path": "/etc/passwd"}, 0.0),
        ],
        "invalid_args": [
            ("text_length", {"text": "x" * 250}, 0.0),
        ],
        "rapid_burst": [
            ("add", {"a": i, "b": 1}, i * 0.05) for i in range(40)
        ],
    }

    summary = [run_session(name, seq) for name, seq in scenarios.items()]
    print(pd.DataFrame(summary).to_string(index=False))