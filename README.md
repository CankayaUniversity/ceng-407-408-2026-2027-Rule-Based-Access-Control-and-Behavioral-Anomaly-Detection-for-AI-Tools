# Rule-Based Access Control and Behavioral Anomaly Detection for AI Tools

## Project Overview

An AI assistant has permission to read a file. It reads the same file hundreds of times in one minute. Each request may be valid, but the pattern deserves a closer look.

Our goal is to **control which tools an AI application can use and identify unusual behavior across a session**. We use the Model Context Protocol (MCP) to connect a local client to tools. The server checks each request against explicit rules. A separate analysis examines how those tools are used over time.

The distinction matters. A burst of activity could come from a legitimate batch job. A behavior flag calls for review, while the access policy determines whether a tool may run.

## Project Objectives

- Require explicit permission for each tool and validate its inputs before execution.
- Show users why a request was allowed or denied and whether an authorized operation succeeded.
- Record enough context to review a sequence of requests without storing file contents in the activity log.
- Study unusual patterns in MCP sessions using call frequency, tool diversity and timing.
- Evaluate rule decisions and anomaly predictions separately, including false alarms and missed anomalies.

## System Architecture

The desktop client sends a tool request to the local MCP server. The server checks permissions and inputs before execution. A solid arrow shows the live request flow. A dotted arrow marks the separate offline analysis.

```mermaid
flowchart TD
    A["Desktop interface"] --> B["MCP client"]
    B --> C{"MCP server: tool allowed?"}
    C -->|No| D["DENY: skip execution"]
    C -->|Yes| E{"Valid inputs?"}
    E -->|No| D
    E -->|Yes| F["ALLOW: run tool"]
    F -->|Success| G["Tool output"]
    F -->|Failure| H["Execution error"]
    D --> I["Log decision and timing in CSV"]
    G --> I
    H --> I
    I --> J["Live Monitor: decision and outcome"]
    I -.-> K["Offline: extract session features"]
    K --> L["Random Forest"]
    L --> M["Session classification for review"]
    classDef allow fill:#d5f9e9,stroke:#16845b,color:#104937
    classDef deny fill:#ffe3df,stroke:#c74842,color:#78211c
    classDef offline fill:#eee8ff,stroke:#8265ca,color:#38246b
    class F,G allow
    class D,H deny
    class K,L,M offline
```

The activity log records the timestamp, session ID, tool, decision, reason and check duration. The desktop displays the operation result separately. Offline predictions have no path back to the access decision.

### A request in practice

Under the initial demo policy, `read_file` and `calculator` are allowed, while `write_file` is denied. If a user requests a permitted file that does not exist, the policy can allow the request even though the read fails. Live Monitor lets the user distinguish the permission decision from the operation result.

### Behavioral analysis

We used a labeled API activity dataset as a **learning exercise** to practice data cleaning, feature engineering and classifier evaluation. The project's focus is behavior within MCP sessions.

In the current prototype, the analysis runs offline. It can help the team investigate patterns such as repeated calls to one tool or unusually short intervals between requests. Predictions cannot grant access, block a call or override a policy decision. Live scoring remains future work.

### Exploratory checks on this branch

- [Offline transfer evaluation](experiments/mcp_transfer) compares session features and a history-based alert on two synthetic runs. Replay the results without downloading a model.
- [Access checks](experiments/access_checks) exercise 39 local MCP requests against a separate test policy. The classifier has no role in these decisions.

These experiments document the CENG 407 pilot. The desktop prototype and the independent CENG 408 evaluation remain separate.

## Technologies

The project spans two semesters. CENG 407 covers the local prototype and exploratory analysis. CENG 408 will build on these tools to integrate advisory scoring and evaluate the system on independent MCP sessions.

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

### Planned work for CENG 408

- **Integration:** Connect the saved scoring pipeline to the desktop monitor. Keep rule decisions independent of model predictions.
- **Model evaluation:** Compare Random Forest with a baseline on independently labeled MCP sessions. Report false alarms, missed anomalies, precision, recall and F1.
- **System testing:** Expand automated coverage to at least 30 policy and input validation cases. Measure access-check overhead separately from inference latency.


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
