# Discussion

This chapter discusses the findings for each research question, followed by the limitations and the remaining work.

## 1. RQ1: Rule-based access control

RQ1 asks how rules can enforce tool permissions and validate inputs in MCP environments. In the prototype, the server applies two checks before a tool runs. It first looks for an explicit ALLOW rule for the requested tool. It then compares the arguments with the limits of that tool. The log stores the decision, its reason and the execution outcome in separate fields, so a policy refusal can be distinguished from a failed execution.

On the separate test server, all 39 requests produced the expected decision. This shows that the checks behaved as designed for the tested cases. It does not show that the prototype prevents attacks in general. The rules inspect tool names and arguments. They do not address poisoned tool descriptions, which are among the MCP threats described in the literature [9], [10].

## 2. RQ2: Transfer from API data to MCP sessions

Exp 9 reached 99.78% accuracy in cross-validation and 99.70% on the API test partition. Both values describe data from the training source and therefore do not answer RQ2. Cantone et al. [4] show how much performance can fall when the data source changes. Their Random Forest reached an F1-score of 99.79% on its own dataset and 25.76% on another.

The saved models could process MCP features and return a score for each pilot session. Exp 9 and Exp 10 agreed on five of six sessions. Both models were trained on the same API records, so their agreement does not indicate that either is correct. In the exploratory study with scripted labels, the Exp 10 forest performed close to random guessing. Exp 9 was not part of that study. We therefore have no evidence that the learned API patterns transfer reliably to MCP sessions. An independent evaluation is needed to answer RQ2.

## 3. RQ3: Effects of domain differences

RQ3 asks which limitations arise from the differences between API records and MCP sessions. The results point to four.

• Duration. The longest pilot lasted 7.08 seconds, while the shortest API training record lasted 60 seconds. A decision tree cannot distinguish values below its lowest split threshold. All six pilot sessions therefore look identical to the forest with respect to duration.

• Aggregation. Each API record summarizes at least two sessions, and an MCP record describes one. Similar feature names do not guarantee the same meaning.

• Tool diversity. The uniqueness ratio is the number of distinct tools divided by the number of calls. Short MCP sessions therefore have high ratios. The five-call session S1 has a ratio of 0.60, while the median of normal API records is 0.01145 and that of outliers is 0.4286. Both models flagged S1, S2 and S3, which have the three highest ratios. These sessions also have the three longest mean intervals, so the pilot cannot separate the two effects.

• Labels. User count separates the two API classes perfectly. The high API scores may partly reflect how the source records were built. An unusual API record and an unusual MCP session may not describe the same behavior.

## 4. Limitations

• The MCP evidence consists of a few artificial sessions and scripted scenarios. It cannot give accurate results about real use.

• All reported model results use one random seed. The test partition was also used by earlier baselines, and five of its rows share feature vectors with training rows.

• The desktop model uses minutes for session duration and scikit-learn 1.9.0. The main experiments use seconds and specify version 1.10.0.

• Neither the latency of access checks and scoring nor the usability of the interface has been evaluated.

## 5. Work planned for CENG 408

• B1 and B5 (Başak Akdoğan): Complete the integration of the interface and advisory scoring. Measure scoring latency separately from policy checks.

• B2 and B6 (Berranur Yüceaktaş): Fix units and feature definitions, move the desktop model to seconds, define the realistic session procedure and prepare independently labeled MCP sessions without the pilots.

• B3 and B7 (Elvin Peren Demirel): Repeat the experiments with multiple seeds, compare the forest with a simple baseline, freeze the pipeline and threshold, and evaluate transfer with precision, recall, F1 and an error analysis.

• B4 and B8 (Sena Şimşek): Extend the default-deny rules and privacy-preserving logs. Automate at least 30 policy and schema checks.

• B9 (Team): Prepare the final report, the Appendix A revision and the defense.
