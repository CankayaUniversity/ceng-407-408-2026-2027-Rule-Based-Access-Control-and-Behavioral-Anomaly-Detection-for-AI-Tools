"""Rebuild Exp 10 from the original API CSV and check the recorded scores."""

import argparse

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from evaluate import features, read_sessions


def verify(path):
    api = pd.read_csv(path, index_col=0).drop_duplicates().dropna()
    api["calls_per_session"] = (
        api["sequence_length(count)"] * api.num_users / api.num_sessions
    )
    train, test = train_test_split(
        api, test_size=0.2, random_state=42, stratify=api.classification
    )
    history, targets = read_sessions()
    windows, expected = [], []
    for target in targets:
        windows.append(features([target]))
        expected.append(float(target["single_score"]))
        if target["pooled_score"]:
            windows.append(features(history[target["pair"]] + [target]))
            expected.append(float(target["pooled_score"]))

    inputs = pd.DataFrame(windows)
    model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    model.fit(train[inputs.columns], train.classification)
    correct = (model.predict(test[inputs.columns]) == test.classification).sum()
    print(f"API training rows: {len(train)}, correct test predictions: {correct}/{len(test)}")
    single = pd.DataFrame([features([s]) for s in targets if s["run"] == "original"])
    for field in single:
        low, high = train[field].min(), train[field].max()
        outside = (~single[field].between(low, high)).sum()
        print(f"{field}: {outside}/{len(single)} outside [{low:g}, {high:g}]")

    scores = model.predict_proba(inputs)[:, list(model.classes_).index("outlier")]
    np.testing.assert_allclose(scores, expected, rtol=0, atol=1e-10)
    print(f"Matched {len(scores)} recorded MCP scores.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("api_csv")
    verify(parser.parse_args().api_csv)
