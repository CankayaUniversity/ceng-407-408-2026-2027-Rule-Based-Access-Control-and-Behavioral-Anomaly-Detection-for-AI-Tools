# Methodology

## 1. Research Objective and Problem Definition

This study investigates whether a behavioral anomaly detection model trained on labeled API access behavior can be applied to MCP tool sessions without retraining. A separate rule-based layer decides whether each tool call may run.

**API vs. MCP Domain Differences and Domain Shift**

| Dimension | API Training Domain | MCP Runtime Domain |
| --- | --- | --- |
| Interaction Pattern | Aggregated HTTP/REST API requests across users and sessions | Sequential MCP tool requests submitted through the desktop client |
| Feature Scale | Multi-user and multi-session counts (num_sessions, num_users) | Cumulative requests within a single MCP server session |
| Time Unit | Source file gives the interval in seconds and the duration in minutes. Duration was converted to seconds before training. | Interval and duration are computed in seconds from request start times. |
| Ground-Truth Labels | Labeled supervised API subset (1,699 × 12 raw; 1,674 cleaned split 1,339 / 335) | No independently labeled MCP ground-truth dataset in the current phase |

These differences can distort the anomaly scores of a model that is applied without retraining. A full evaluation on independently labeled MCP sessions is deferred to CENG 408 (B6–B7).

## 2. System Architecture

Access decisions (ALLOW / DENY) and anomaly scores are produced separately. Policy rules and input validation determine whether a tool may run. Model outputs are advisory and never grant, block or override execution.

**Roles and Components**

• Admin: Manages registered tools and shared policy rules (ALLOW / DENY, with default denial for unlisted or removed rules), views all local sessions in Activity Logs and inspects advisory scores.

• User: Sends tool requests through the client, sees only the requests of the current sign-in and cannot change shared policies.

• Client and MCP server: The client sends tool requests over stdio. The server enforces the allowlist and checks parameters and paths, including numeric bounds, symbolic links, permitted file names and write size. It measures the duration of each rule check and records the request without raw arguments, file contents or credentials.

• Behavioral scoring layer: The admin interface uses the saved Exp 9 Random Forest to evaluate each session after its second request and again after each subsequent request. Allowed and denied attempts both contribute to the session history, although a denied request skips tool execution. Counting denied attempts can shift the timing and volume features relative to the API records.

Classification classes. The Random Forest is trained on the two classes of the API training dataset, normal and outlier. The training partition contains 885 normal and 454 outlier records. The test partition contains 221 normal and 114 outlier records. Outlier is the positive class for precision, recall and F1. The desktop interface shows the same classes as Normal and Anomalous. An outlier is an unusual record, not a confirmed attack.

The Admin and User roles determine which interface features and records are available. Tool permissions are shared across accounts. Administrators can create and delete custom tools, edit individual rules, or review pending changes from a JSON rule set before applying them.

<p align="center"><img src="images/image6.png" alt="System Architecture"></p>

An ALLOW decision authorizes an execution attempt. For example, a permitted file read may still fail if the file is missing. Model predictions never change the recorded decision.

## 3. Feature Engineering Methodology

Feature selection used checks for repeated records, feature removal and a comparison of twelve Random Forests. Exp 9 is the primary candidate and Exp 10 is the engineered alternative.

| Dimension | API Measurement | MCP Pilot Measurement | Notes |
| --- | --- | --- | --- |
| Call Volume | sequence_length(count) (Exp 9) or calls_per_session (Exp 10) | Count of tool calls in a session | calls_per_session estimates calls per session from users, uniqueness, and sessions |
| Diversity | api_access_uniqueness | Distinct tools divided by calls | Working hypothesis across domains |
| Timing | inter_api_access_duration(sec) | Mean interval between request starts | Zero-call and missing records excluded |
| Duration | vsession_duration(min) × 60 | Seconds from first to last request start | Compared in seconds in both domains |

For the categorical baselines that use ip_type and source, encoders are fitted only on training data. Exp 9 uses numeric features only.

## 4. Multicollinearity Analysis

We reviewed multicollinearity through pairwise correlations and the variance inflation factor, VIF = 1 / (1 − R²). An example is the strong association between num_sessions and num_users. Redundant predictors can distort feature importance. We checked each candidate exclusion against the cross-validation results and against the measurements available in a single MCP session.

## 5. Model Selection and Experimental Design

The controlled API comparison uses a 200-tree Random Forest with seed 42 and five-fold stratified cross-validation on the 1,339 training records. Logistic Regression serves as a linear reference, with StandardScaler fitted separately in each training fold. The table lists the inputs of the twelve experiments. Their results are reported in Experiments and Experimental Results, Section 1.

| Exp | Inputs | Purpose |
| --- | --- | --- |
| 1 | All nine predictors | Reference with all available predictors |
| 2 | Reduced baseline (without users and sessions) | Effect of removing users and sessions |
| 3 | Reduced baseline plus estimated calls/session | Effect of adding the engineered feature |
| 4 | All predictors plus estimated calls/session | Effect of adding the engineered feature to all predictors |
| 5 | Estimated calls/session and uniqueness | Engineered feature with diversity |
| 6 | Uniqueness alone | Diversity as a single input |
| 7 | Sequence length, distinct APIs, both times | Original volume measure with distinct APIs |
| 8 | Estimated calls/session, distinct APIs, both times | Engineered volume measure with distinct APIs |
| 9 | Sequence length, uniqueness, both times | Four original inputs with MCP counterparts |
| 10 | Estimated calls/session, uniqueness, both times | Engineered volume measure in place of sequence length |
| 11 | Exp 5 plus request interval | Contribution of request interval |
| 12 | Exp 5 plus session duration | Contribution of session duration |

All twelve experiments use a single random seed. In CENG 408, we will repeat the experiments with multiple seeds and report the average and standard deviation of each metric. The spread between seeds will show how sensitive the results are to random initialization and fold assignment.

## 6. Feature Removal and Importance

We removed one Exp 9 input at a time and retrained the forest on the same five folds. Comparing each reduced model with the full model shows whether the remaining inputs can compensate for the missing one. Impurity importance answers a different question. It describes how much each input contributes to the splits of the trained forest. Results are reported in Experiments and Experimental Results, Section 2.

## 7. Time Unit Standardization

The twelve experiments, the API test and the six-session pilot use seconds for both request interval and session duration. The API preprocessing script multiplies the source duration by 60, and the MCP feature extraction computes elapsed seconds from request start times. One exploratory study used minutes and is reported separately.

The desktop prototype is a separate case. Its model file was built from the source column in minutes. The application therefore computes the session duration in seconds, divides it by 60 for the model and displays seconds to the user. Its results are reported separately. In CENG 408, we will replace this file with a model trained on seconds, so that the experiments and the application use one unit (B2).

A single request has no interval, so scoring starts with the second request. The interface reports the duration of each policy check separately in milliseconds.

## 8. MCP Pilot and Domain Transfer

We applied both 200-tree forests to six MCP sessions with 300 calls in total and did not retrain them on MCP data. A script generated the sessions with a fixed number of calls, one or three tools, and a fixed pause between calls. We grouped the calls by session, computed the four inputs of each model and recorded the predicted class and score. The sessions have no independent labels, so the comparison can show agreement between Exp 9 and Exp 10 but not accuracy.

## 9. Model and Demo Consistency

The desktop prototype uses one dataset, the API Access Behaviour Anomaly Dataset, and one deployed classifier, Exp 9. Exp 10 and Logistic Regression are research comparisons. The application loads the saved model without retraining it on MCP requests.

| Property | Desktop implementation |
| --- | --- |
| Model artifact | exp9/exp9.joblib, verified against exp9/model_config.json |
| Classifier | Random Forest, 200 trees, random seed 42 |
| Inputs | Mean request interval (s), session duration (converted to minutes for this model file), request count and distinct-tool proportion |
| Scoring scope | Cumulative history of one MCP server session, beginning with the second request |
| Access enforcement | Shared default-deny policy and server-side input validation |
| Model availability | The admin dashboard opens while the model loads. Requests received during loading are scored once the model is ready. |

### 9.1. Dashboard and Behavior Analysis

The dashboard displays request totals, allowed and denied requests, and active sessions. An active session has at least one request in the five minutes preceding the dashboard refresh. This interval is used only for the activity counter. It does not limit the history used by Exp 9.

The Behavior Analysis page displays the current session prediction and anomaly score. The summary groups requests by session and counts each eligible session once. The anomaly rate is the proportion of scored sessions classified as unusual. Sessions with fewer than two requests are excluded. Administrators can view all logged sessions or restrict the summary to the current sign-in.

### 9.2. Offline Sample and Live Predictions

The interface displays a reproducible sample of 24 held-out API records, with 12 from each class. The sample accuracy and prediction matrix describe those 24 records only. Table 13 reports the full 335-record test results. Neither result measures accuracy on live MCP sessions, which lack independent reference labels.

## 10. Reproducibility

• Splits and overlap: Reconstructing the 1,339 / 335 stratified split with seed 42 shows five test rows that share an identical Exp 9 or Exp 10 feature vector with training rows. Among the cleaned records, 18 additional rows repeat an Exp 9 feature vector.

• Scripts and versions: The scripts are in the data_preprocessing directory of the feature/mcp-pilot branch. experiments.py, ablation_study.py, model_comparison.py and compare_transfer.py write the reported results to results/v2. The requirements file specifies pandas 3.0.3 and scikit-learn 1.10.0.

• Desktop model: exp9/model_config.json records scikit-learn 1.9.0 but not the Python or pandas versions. The build script is build_exp9.py. Its input column order also differs from the research script, so the two models can give slightly different scores for the same session.

## 11. Usability Testing Methodology

The planned evaluation asks first-time users to submit allowed and denied requests, distinguish access decisions from execution outcomes, and interpret a session warning. Admin tasks include creating and deleting a custom tool, reviewing pending rules and applying a rule set. The evaluation will compare task completion and error rates before and after revisions, including whether participants understand the timing units and distinguish offline sample results from live predictions.
