"""Replay the two synthetic session studies from recorded scores."""

import csv
from collections import defaultdict
from pathlib import Path

SESSIONS = Path(__file__).with_name("sessions.csv")


def read_sessions(path=SESSIONS):
    history = defaultdict(list)
    targets = []
    with path.open(newline="") as source:
        for row in csv.DictReader(source):
            row["tools"] = set(row["tools"].split("|"))
            row["calls"] = int(row["calls"])
            row["elapsed_s"] = float(row["elapsed_s"])
            if row["task"] == "history":
                history[row["pair"]].append(row)
            else:
                targets.append(row)
    return history, targets


def features(window):
    calls = sum(s["calls"] for s in window)
    elapsed = sum(s["elapsed_s"] for s in window)
    tools = set().union(*(s["tools"] for s in window))
    # Intervals never span session boundaries.
    return {
        "calls_per_session": calls / len(window),
        "api_access_uniqueness": len(tools) / calls,
        "inter_api_access_duration(sec)": elapsed / (calls - len(window)),
        "vsession_duration(min)": elapsed / len(window) / 60,
    }


def predictions(past, target):
    known = set().union(*(s["tools"] for s in past))
    single = float(target["single_score"]) > 0.5
    yield "Single", single
    yield "New tool", bool(target["tools"] - known)
    if target["pooled_score"]:
        pooled = float(target["pooled_score"]) > 0.5
        yield "Pooled", pooled
        yield "Hybrid", pooled if target["calls"] < 30 else single


def evaluate(history, targets):
    counts = defaultdict(lambda: [0, 0, 0, 0])
    for target in targets:
        actual = target["role"] == "A"
        for method, alarm in predictions(history[target["pair"]], target):
            counts[target["run"], method][2 * actual + alarm] += 1
    return counts


if __name__ == "__main__":
    print("Run        Method      TN  FP  FN  TP    Acc   Prec Recall     F1")
    for (run, method), counts in evaluate(*read_sessions()).items():
        tn, fp, fn, tp = counts
        print(f"{run:10} {method:10} {tn:3} {fp:3} {fn:3} {tp:3} "
              f"{(tn + tp) / sum(counts):6.1%} {tp / (tp + fp):6.1%} "
              f"{tp / (tp + fn):6.1%} {2 * tp / (2 * tp + fp + fn):6.1%}")
