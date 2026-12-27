# Rule-Based Access Control and Behavioral Anomaly Detection for AI Tools

[CENG 407 Final Project Report](docs/CENG407_Final_Report.docx) · [Chapters](docs/) · [Wiki](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/wiki) · [Demo](demo/) · [Installation and execution](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/blob/feature/mcp-pilot/data_preprocessing/RUNNING.md)

# Introduction &amp; Problem Statement

AI applications increasingly rely on external tools to perform operations such as reading files, processing data and executing calculations. The Model Context Protocol (MCP) provides a standardized way for AI applications to interact with these tools.

However, an individually authorized request may still be part of an unusual sequence of operations. For example, an AI agent may repeatedly access a permitted file within a short period. Traditional rule-based access control can verify individual requests but may overlook unusual behavioral patterns across a session.

This creates a need to examine both individual access decisions and session-level behavior while maintaining a clear separation between authorization and anomaly detection.

## Project Aim

The project aims to investigate how rule-based access control and machine learning-based behavioral analysis can complement each other in MCP environments.

| Can this tool call proceed? | Is the session unusual? |
| --- | --- |
| A local MCP server checks each request against a configurable allowlist and validates its arguments before execution. | A Random Forest classifier is evaluated using behavioral features such as call frequency, timing and tool diversity. |

Only the access rules determine whether a tool runs. Behavioral predictions remain advisory and cannot grant or revoke access.

## Research Questions

• RQ1: How can rule-based access control be used to enforce tool permissions and validate input parameters in MCP environments?

• RQ2: To what extent can behavioral patterns learned from API activity data be transferred to MCP tool sessions?

• RQ3: What limitations arise from differences between API activity data and MCP session behavior when applying a trained anomaly detection model?

## Project Significance

The project addresses the limitations of evaluating AI tool requests individually by investigating behavioral patterns across multiple interactions.

It also examines whether an API-trained machine learning model can be applied to MCP environments without retraining and which limitations arise.

## 2. System Architecture

Access decisions (ALLOW / DENY) and anomaly scores are produced separately. Policy rules and input validation determine whether a tool may run. Model outputs are advisory and never grant, block or override execution.

**Roles and Components**

• Admin: Manages registered tools and shared policy rules (ALLOW / DENY, with default denial for unlisted or removed rules), views all local sessions in Activity Logs and inspects advisory scores.

• User: Sends tool requests through the client, sees only the requests of the current sign-in and cannot change shared policies.

• Client and MCP server: The client sends tool requests over stdio. The server enforces the allowlist and checks parameters and paths, including numeric bounds, symbolic links, permitted file names and write size. It measures the duration of each rule check and records the request without raw arguments, file contents or credentials.

• Behavioral scoring layer: The admin interface uses the saved Exp 9 Random Forest to evaluate each session after its second request and again after each subsequent request. Allowed and denied attempts both contribute to the session history, although a denied request skips tool execution. Counting denied attempts can shift the timing and volume features relative to the API records.

Classification classes. The Random Forest is trained on the two classes of the API training dataset, normal and outlier. The training partition contains 885 normal and 454 outlier records. The test partition contains 221 normal and 114 outlier records. Outlier is the positive class for precision, recall and F1. The desktop interface shows the same classes as Normal and Anomalous. An outlier is an unusual record, not a confirmed attack.

The Admin and User roles determine which interface features and records are available. Tool permissions are shared across accounts. Administrators can create and delete custom tools, edit individual rules, or review pending changes from a JSON rule set before applying them.

<p align="center"><img src="docs/images/image6.png" alt="System Architecture"></p>

An ALLOW decision authorizes an execution attempt. For example, a permitted file read may still fail if the file is missing. Model predictions never change the recorded decision.

## Technologies

### Application and access control

| Technology | Role in the project |
|---|---|
| Python | Implements the client, server, access checks and analysis scripts. |
| PySide6 (Qt for Python) | Provides the request console, policy editor and live activity monitor. |
| Model Context Protocol (MCP) and Python SDK | Expose local tools and carry requests and responses between client and server. |
| Standard input/output (stdio) and asyncio | Connect the desktop client to the local server process and handle asynchronous calls. |
| JSON and CSV | Store tool permissions in JSON and record decisions, reasons and timing in CSV. |

### Behavioral analysis and evaluation

| Technology | Role in the project |
|---|---|
| pandas and NumPy | Prepare activity records and calculate session features such as call intervals and tool diversity. |
| scikit-learn | Build preprocessing pipelines, train Random Forest classifiers and evaluate predictions using cross-validation and classification metrics. |
| joblib | Save trained pipelines and reload them for repeatable experiments. |
| Matplotlib and Seaborn | Visualize model comparisons and feature importance. |

### Testing and collaboration

| Technology | Role in the project |
|---|---|
| Python verification scripts and Qt Test | Check tool responses, policy behavior and desktop interactions in isolated test runs. |
| Git and GitHub | Track code changes and organize work across development branches. |
| GitHub Wiki and Markdown | Maintain the project plan, technical documentation and research notes. |

## 5. Work planned for CENG 408

• B1 and B5 (Başak Akdoğan): Complete the integration of the interface and advisory scoring. Measure scoring latency separately from policy checks.

• B2 and B6 (Berranur Yüceaktaş): Fix units and feature definitions, move the desktop model to seconds, define the realistic session procedure and prepare independently labeled MCP sessions without the pilots.

• B3 and B7 (Elvin Peren Demirel): Repeat the experiments with multiple seeds, compare the forest with a simple baseline, freeze the pipeline and threshold, and evaluate transfer with precision, recall, F1 and an error analysis.

• B4 and B8 (Sena Şimşek): Extend the default-deny rules and privacy-preserving logs. Automate at least 30 policy and schema checks.

• B9 (Team): Prepare the final report, the Appendix A revision and the defense.

<h2 align="center"> Project Team</h2>

<p align="center">
  <strong>Çankaya University</strong><br>
  Department of Computer Engineering<br>
  CENG 407–408  Project | 2026–2027
</p>

<table align="center">
  <thead>
    <tr>
      <th align="center">Team Member</th>
      <th align="center">Student ID</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center"><b>Başak Akdoğan</b></td>
      <td align="center"><code>202211003</code></td>
    </tr>
    <tr>
      <td align="center"><b>Berranur Yüceaktaş</b></td>
      <td align="center"><code>202311405</code></td>
    </tr>
    <tr>
      <td align="center"><b>Elvin Peren Demirel</b></td>
      <td align="center"><code>202211021</code></td>
    </tr>
    <tr>
      <td align="center"><b>Sena Şimşek</b></td>
      <td align="center"><code>202311066</code></td>
    </tr>
  </tbody>
</table>

<h3 align="center"> Project Advisor</h3>

<p align="center">
  <strong>Arda Sezen</strong><br>
  Çankaya University
</p>
