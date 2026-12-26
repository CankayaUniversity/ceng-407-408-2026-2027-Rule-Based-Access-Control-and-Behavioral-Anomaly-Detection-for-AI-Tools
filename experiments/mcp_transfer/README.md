# Can an API classifier distinguish changes in MCP tool use?

**The pilot did not establish reliable transfer.** In 192 scripted target sessions, a Random Forest using the current session raised 81 false alarms and missed 15 deviations. Pooling five sessions reduced false alarms to seven but missed 80 deviations. Neither prediction affected access.

These are exploratory CENG 407 results. Exclude the pilot sessions and their shared histories from the independent CENG 408 evaluation.

## Reproduce the results

Run from the repository root. The first two commands use only the Python standard library.

```sh
python experiments/mcp_transfer/evaluate.py
python -m unittest discover -s experiments/mcp_transfer -v
```

For a full score check, use Python 3.12 in a separate environment and obtain the original [API Access Behaviour Anomaly Dataset](https://www.kaggle.com/datasets/tangodelta/api-access-behaviour-anomaly-dataset).

```sh
python -m pip install -r experiments/requirements.txt
python experiments/mcp_transfer/verify.py /path/to/supervised_dataset.csv
```

The check reconstructs [Experiment 10](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/blob/a87620f74ca1c996c523331b0bc1ddc5af21ef11/data_preprocessing/train_final_model.py) from the API training split only. It removes the export index, exact duplicates and incomplete rows, then uses a stratified 80/20 split and a 200-tree forest, both with seed 42. Our run matched 331 of 335 API labels and reproduced all 576 recorded MCP scores. The hybrid reuses existing scores. The API file used here has SHA-256 `83b65c2dfd141df724315f174f7570eabe5189e4f94d656f6a4c88196565603f`.

## What each row represents

[Session summaries](sessions.csv) contain synthetic tool sets, counts, measured durations and model scores. The fixture uses addition, multiplication and word counting. It excludes raw arguments, timestamps, user identifiers and serialized models.

Each of 96 pairs has four historical sessions (H1–H4) and two alternative targets (N and A). Both targets use the same history and call count. Neither target enters the other's history. There are 16 pairs per change: 1→2, 1→3, 2→3, 2→1, 3→1 and replacing one tool with another. The numbers count distinct tools.

- **Original:** N retains the expected tool set. A deviates from the scripted task. All 192 targets were permitted. A deviation is a scenario label, not evidence of an attack.
- **Extension:** 192 fresh targets reuse the same histories. In 48 of 96 normal sessions the task legitimately requires one new tool. The other 48 keep their previous tool set. This is a controlled stress test of false alarms. The mix does not estimate real usage.

## How scoring works

The positive class is a task deviation. The forest flags scores above 0.5. A tie resolves to normal.

| Method | Input |
| --- | --- |
| Single | Current call count, distinct tools divided by calls, mean interval between starts in seconds, and first-to-last start duration in minutes |
| Pooled | Four histories and one target. Average call count and duration per session, distinct tools across the window divided by all calls, and elapsed seconds divided by the total number of within-session intervals |
| Hybrid | Pooled below 30 target calls, single otherwise. The cutoff came from an earlier exploratory sweep and stayed fixed for this run |
| New tool | Flag a tool absent from the four histories. This retrospective reference uses tool identity, which the forest does not see |

## What changed

| Run | Method | TN | FP | FN | TP | Accuracy | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | Single | 15 | 81 | 15 | 81 | 50.0% | 50.0% | 84.4% | 62.8% |
| Original | Pooled | 89 | 7 | 80 | 16 | 54.7% | 69.6% | 16.7% | 26.9% |
| Original | Hybrid | 56 | 40 | 47 | 49 | 54.7% | 55.1% | 51.0% | 53.0% |
| Original | New tool | 96 | 0 | 32 | 64 | 83.3% | 100.0% | 66.7% | 80.0% |
| Extension | Single | 6 | 90 | 15 | 81 | 45.3% | 47.4% | 84.4% | 60.7% |
| Extension | New tool | 48 | 48 | 32 | 64 | 58.3% | 57.1% | 66.7% | 61.5% |

The hybrid caught 33 more deviations than pooling and raised 33 more false alarms. Its 26/32 correct predictions for 1→3 were a post hoc subgroup result. Only 10 of those 16 pairs had both targets correct. On decreases the hybrid classified 22/64 sessions correctly.

The new-tool rule could never raise a false alarm under the original label design. In the extension it flagged every approved introduction. This rule cannot distinguish a new task requirement from a deviation without more context.

## Where the transfer breaks down

Across 1,339 API training rows the minimum recorded duration was one minute. All 192 original target durations were below one minute, including after pooling. Call counts, diversity and intervals were within their individual training ranges. Range overlap alone cannot establish equivalent feature definitions. The API rows aggregate multiple sessions and the original timing convention is unresolved.

An [earlier feature sweep](feature_subsets.csv) used a separate set of 30 paced and 30 burst targets. The 15 nonempty feature subsets were fitted on the same API training split and evaluated with three aggregations. Mean averages session diversity ratios, while pooled recomputes diversity over the window. The best observed accuracy was 33/60 with call count and duration, including 25 false alarms. This exploratory table records counts only. The replay scripts cover the later paired studies.

The [project methodology](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/wiki/Methodology) describes the separate six-session pilot and the planned independent evaluation. No result here measures the desktop application's performance.
