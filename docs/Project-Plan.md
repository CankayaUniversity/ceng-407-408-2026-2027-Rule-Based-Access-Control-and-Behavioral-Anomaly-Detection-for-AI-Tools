# Project Plan

The table compares the items of the project proposal [15] with the work completed by the end of CENG 407. “Partially completed” means that a working version or a first result exists but its evaluation or integration remains open.

| Proposal item | Status | Completed in CENG 407 | Planned for CENG 408 |
| --- | --- | --- | --- |
| Scope and literature review | Completed | Scope revised. Related work compared. | Update the review for the final report (B9). |
| API dataset preparation | Completed | 1,674 records cleaned, analyzed and partitioned. | Verify how the source aggregated its measurements (B2). |
| Random Forest on API behavior | Partially completed | Twelve configurations and a linear baseline evaluated with one random seed. | Repeat with multiple seeds. Freeze the pipeline and threshold (B3). |
| Rule-based access control for MCP tools | Partially completed | Default-deny rules, parameter checks and logging work in the prototype. 39 requests tested on a separate server. | Extend the rules and automate at least 30 checks on the desktop application (B4, B8). |
| Desktop client and MCP server | Partially completed | Working prototype with User and Admin roles. | Complete the integration (B1). |
| Advisory session scoring | Partially completed | The prototype scores a session from its second request. | Move the desktop model to seconds and complete the integration (B2, B5). |
| Evaluation on MCP sessions without retraining | Partially completed | Pilot with six artificial, unlabeled sessions. Exploratory scripted study. | Evaluate on independently labeled sessions from a realistic procedure (B6, B7). |
| Access-check and scoring latency | Partially completed | The duration of each rule check is logged. No latency study was carried out. | Measure both latencies separately (B5). |
| Usability evaluation | Planned | Tasks defined. | Carry out the evaluation and report the results (B1, B9). |

## 1. Project overview

The team developed a local Model Context Protocol (MCP) prototype that checks whether a tool call is permitted and monitors session behavior. The access policy determines whether a request may proceed. A separate classifier flags unusual sessions for review without granting or revoking access.

## 2. Project objectives

• Demonstrate permitted, denied and invalid requests using a local MCP client and server.

• Define behavioral features that have comparable meanings in API and MCP data.

• Evaluate whether a Random Forest trained on API behavior can identify anomalous MCP sessions without retraining.

• Measure access-check overhead and scoring latency separately from classification performance.

## 3. Project Gantt chart

<p align="center"><img src="images/image2.png" alt="Project Gantt chart"></p>

The fall schedule reconstructs approximate work periods from the roadmap and course milestones. January is reserved as a tentative transition period. Spring dates are estimates pending the CENG 408 calendar. Bar length represents calendar time, not effort or completion. Arrows show dependencies between work packages.

**Task dependencies**

A finish-to-start relation means that the first task must end before the second can start. In a start-to-start relation, the second task can start only after the first has started. In a finish-to-finish relation, the second task can end only after the first has ended. The plan contains no start-to-finish relation.

| Type | Work packages | Reason |
| --- | --- | --- |
| Start-to-start | A1 → A2, A2 → A3 | The dataset search needs an initial scope. Method planning needs a first view of the available data. |
| Start-to-start | A3 → A5 | Demo work can begin once the first access rules and architecture are drafted. |
| Finish-to-start | A2 → A4 | The pilot studies need the cleaned and partitioned dataset. |
| Finish-to-finish | A4 → A5, A4 → A6 | The demo and the report cannot be completed before the selected model and pilot results are available. |
| Finish-to-finish | A5 → A7 | The presentation cannot be completed before the demo is finished. |
| Finish-to-start | A4 → B2, A5 → B1, A5 → B4 | CENG 408 definitions build on the pilot findings. Integration and rule work build on the demo. |
| Finish-to-finish | B2 → B3 | The model cannot be frozen before units and feature definitions are final. |
| Finish-to-start | B1 → B5, B3 → B5 | Scoring needs the integrated client and the frozen model. |
| Finish-to-start | B2 → B6, B4 → B8 | Sessions need final feature definitions. Tests need the completed rules. |
| Finish-to-start | B3 → B7, B6 → B7 | Transfer evaluation needs the frozen model and the labeled sessions. |
| Finish-to-finish | B5, B7, B8 → B9 | The final report cannot be completed before all evaluations end. |

## 4. Planned and actual schedule

The planned periods differ from the dated records in the repository and the project Wiki. Commit and Wiki dates show when work was uploaded. They do not measure how long a task took. The chart in Section 3 keeps the planned periods. A7 is not listed because it has no dated record in the repository.

| ID | Planned | Dated project records | Main reason for the difference |
| --- | --- | --- | --- |
| A1 | Oct–15 Nov | Repository created on 14 October. Scope described on 15 November. Literature page revised for the current topic on 22 December. | The scope changed after 8 December. |
| A2 | 1–29 Nov | First dataset page on 29 November. Preprocessing code for the API dataset from 21 to 23 December. | The first datasets did not fit the revised task. |
| A3 | Nov–13 Dec | Evaluation strategy on 29 November and 8 December. Current methodology page on 25 December. | Methods were rewritten for the revised scope. |
| A4 | Dec | Twelve experiments and first pilot on 24 December. Seconds-based rerun on 26 December. | The task depended on A2 and needed a rerun after the time-unit correction. |
| A5 | Dec | First desktop demo with a separate model on 25 December. Updated demo with Exp 9 on 26 December. | The final version needed the selected Exp 9 model. |
| A6 | 1–25 Dec | Report and Appendix A uploaded on 27 December. | Results changed until 26 December. |

Three causes explain most of the deviation.

• Change of scope and techniques. The README revision of 8 December still described an MCP security gateway with content inspection, embedding-based anomaly scores and an external decision model. The current proposal [15] narrowed the work to rule-based access control and behavioral anomaly detection. The literature, methodology and dataset work had to be revised.

• Search for a suitable dataset. The first main datasets were MCPTox, AgentDojo, BFCL and AgentDrift. They were chosen to test tool poisoning, prompt injection, benign calls and multi-step attacks. The revised task needed labeled measurements of request volume, diversity and timing. We therefore selected the API access dataset [13].

• Data analysis and feature engineering. This work took longer than planned. We found repeated and incomplete records, mixed time units and a user count that separates the two classes perfectly. These findings led to twelve feature configurations and a seconds-based rerun.

As a result, preprocessing, model experiments and demo development were concentrated in the second half of December. This left no time for an independent MCP evaluation in CENG 407, which is now planned as B6 and B7.

## 5. Work packages and responsibilities

Team means Başak Akdoğan, Berranur Yüceaktaş, Elvin Peren Demirel and Sena Şimşek. The IDs below match the chart. Fall assignments reflect the team's account of its work. Spring leads are proposed.

**CENG 407 · October–December 2026**

| ID | Work package | Period | Responsibility | Scope |
| --- | --- | --- | --- | --- |
| A1 | Scope and literature | Oct–15 Nov | Team | Define the scope and compare related approaches to authorization and behavioral monitoring. |
| A2 | Dataset and preprocessing | 1–29 Nov | Team | Document labels, missing values, duplicate records and the data split. |
| A3 | Methodology and planning | Nov–13 Dec | Team | Define evaluation criteria, access rules, work packages and the proposed architecture. |
| A4 | API and MCP pilot studies | Dec | Team | Review model behavior, session features and the limits of transferring API models to MCP. |
| A5 | Demo development | Dec | Team | Build the local demonstration. All members review the demo. |
| A6 | Report and Appendix A | 1–25 Dec | Team | Review all seven appendix sections and assemble the report and Wiki pages. |
| A7 | Presentation and exhibition | 1–28 Dec | Team | Prepare English slides, rehearse together and present the prototype. |

**CENG 408 · February–June 2027**

| ID | Work package | Period | Proposed lead | Scope |
| --- | --- | --- | --- | --- |
| B1 | Desktop Application Integration | Feb–Mar | Başak | Complete the connection between the interface and the MCP client. Distinguish authorization from execution outcomes. |
| B2 | Data and feature definitions | Feb–Mar | Berranur | Define units, aggregation, missing values and session boundaries in a reproducible pipeline. Move the desktop model to seconds. |
| B3 | Model development | Feb–Mar | Elvin | Compare Random Forest with a simple baseline over multiple random seeds. Freeze the selected pipeline and threshold. |
| B4 | Access rules and logging | Feb–Mar | Sena | Extend the default-deny rules, parameter checks and privacy-preserving event logs. |
| B5 | Scoring and latency | Apr–May | Başak | Complete advisory scoring and measure latency. Verify that scores cannot change access decisions. |
| B6 | Independent MCP sessions | Apr | Berranur | Define a realistic session procedure. Prepare independently labeled sessions, exclude pilots and verify feature compatibility. |
| B7 | Transfer evaluation | May | Elvin | Evaluate the frozen model on reviewed sessions. Report errors, precision, recall, F1 and uncertainty. |
| B8 | Policy and schema tests | Apr–May | Sena | Automate at least 30 checks and report rule outcomes separately from classifier metrics. |
| B9 | Final report and defense | May–Jun | Team | Reproduce the demo, revise Appendix A and prepare the final report and defense together. |

## 6. CENG 408 individual responsibilities

| Member | Technical packages | Peer review |
| --- | --- | --- |
| Başak Akdoğan | B1 and B5 · Integration and performance | B4 and B8 |
| Berranur Yüceaktaş | B2 and B6 · Data preparation and validation | B1 and B5 |
| Elvin Peren Demirel | B3 and B7 · Modeling and evaluation | B2 and B6 |
| Sena Şimşek | B4 and B8 · Policy implementation and testing | B3 and B7 |

Each member will lead two technical packages, review two others and share B9 equally. The team will review workload weekly and redistribute unfinished tasks if the expected effort becomes uneven. B7 will start once the B3 model is frozen and the B6 sessions have passed independent review.

## 7. Risk management

| Risk | Probability | Impact | Planned response |
| --- | --- | --- | --- |
| API and MCP features use different units or meanings | High | High | Verify definitions before training and exclude incompatible features. |
| Labeling bias | Medium | High | Write the labeling criteria before scoring. Two members label each session independently, without seeing model predictions. Report their disagreements. |
| Pilot data influence the final evaluation | Low | High | Exclude exploratory sessions, keep windows from each session together and freeze the threshold before testing. |
| Version compatibility between experiment and desktop environments | High | Medium | Pin one set of library versions for training and scoring. Rebuild the model file after each version change and repeat the stored test predictions. |
| Delays affect live scoring | Medium | Medium | Demonstrate authorization live and clearly label any offline scoring step. |
| Private information enters shared material | Low | High | Use synthetic examples and exclude local accounts, raw user logs and credentials. |
| Team workloads diverge | Medium | Medium | Review outstanding tasks and reassign work before the next milestone. |

Probability and impact are team estimates on a three-level scale. Labeling bias can enter in two places. The API labels come from the dataset provider, and their assignment procedure is not documented in the files we used. The team will assign the MCP labels in CENG 408. The version risk is already present. The experiment requirements specify scikit-learn 1.10.0, while the desktop model was built with 1.9.0.

## 8. Project management and communication

The team will use a shared task board to record responsibilities, dependencies and review decisions. At each weekly meeting, members will check progress against the schedule and agree on the next deliverables. The team will preserve the approved plan and record subsequent changes with their date, reason and impact.

The team will maintain the plan and its embedded Gantt chart on the Project Plan Wiki page. Technical methods will be documented in Methodology, findings in the evaluation report and changes to proposed techniques in Appendix A, item 3.
