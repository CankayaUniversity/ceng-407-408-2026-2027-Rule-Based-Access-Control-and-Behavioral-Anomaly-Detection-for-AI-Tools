# Desktop Demo Implementation

## 1. Purpose and architecture

The desktop prototype demonstrates the separation of authorization and behavioral scoring. The client submits requests to a local MCP server over stdio. The server applies the shared default-deny policy and input validation before attempting execution. The recorded access decision is distinct from the execution result. The Random Forest prediction is advisory and cannot override access rules.

## 2. User and administrator interfaces

The User role submits requests and sees only the records of its own sign-in. The Admin role manages tools and shared policies, reviews activity logs and inspects advisory scores. Administrators can review pending JSON rule changes before applying them.

Figures 9 to 12 show the administrator view during a local test session with six requests. The server allowed four requests and denied two.

<p align="center"><img src="images/image12.png" alt="Figure 9. Dashboard with request totals, access decisions and recent requests."></p>

**Figure 9. Dashboard with request totals, access decisions and recent requests.**

<p align="center"><img src="images/image13.png" alt="Figure 10. Live Monitor with the request trace and the activity of the current session."></p>

**Figure 10. Live Monitor with the request trace and the activity of the current session.**

In Figure 10, request A6 asks for report.txt, which does not exist. The policy allows the request, and the execution result is Unavailable. Request A3 was denied by the rule for write_file. Request A4 was denied because its input exceeded the numeric limit.

<p align="center"><img src="images/image14.png" alt="Figure 11. Access Policies page with tool permissions and the panel for pending rules."></p>

**Figure 11. Access Policies page with tool permissions and the panel for pending rules.**

<p align="center"><img src="images/image15.png" alt="Figure 12. Behavior Analysis page with the live session score and the offline API sample."></p>

**Figure 12. Behavior Analysis page with the live session score and the offline API sample.**

In Figure 12, the model classified the test session as anomalous although it contained only six ordinary test requests. No reference label exists for this session. The result illustrates why live scores must be treated as advisory. The sample accuracy of 100% refers only to the 24 API records shown on the page.

## 3. Model integration and timing

The prototype loads exp9/exp9.joblib with its model configuration. This file expects the request interval in seconds and the session duration in minutes, while the seconds-based experiments use models/exp9_seconds.joblib. The two files must not be interchanged. The application performs the conversion before scoring and displays seconds. The desktop model will be aligned to seconds in CENG 408.. The first request establishes the session start time. The advisory score is updated from the second request onward and includes both allowed and denied attempts.

## 4. Evaluation and limitations

The interface presents an offline sample of 24 API records, twelve per class. The sample is drawn from the 335-record API test partition. Its accuracy does not replace the full test result and does not describe live MCP predictions. Planned usability tasks include allowed and denied requests, interpreting warnings and managing policies. We have not measured accuracy on independently labeled MCP sessions or completed a usability study.
