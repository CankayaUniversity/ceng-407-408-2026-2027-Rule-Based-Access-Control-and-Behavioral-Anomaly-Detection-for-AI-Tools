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
