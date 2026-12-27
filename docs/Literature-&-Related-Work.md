# Literature &amp; Related Work

## 1. Introduction

An AI application can use the Model Context Protocol (MCP) to call external tools. Consider a client that sends dozens of valid requests to an approved calculator tool in a few seconds. Each request may satisfy the access policy, yet the pattern may be unusual for a session. Conversely, a single rejected request may simply reflect a typing error.

This distinction motivates two complementary parts of our project. Rules determine whether a tool may run. A Random Forest trained on labeled API access data separately flags unusual MCP sessions for analysis. This review examines the evidence for both approaches and the challenges of applying a classifier to a new data source.

## 2. Theoretical Background

### 2.1 Model Context Protocol

An MCP host manages client connections to servers that expose tools. A client can discover the available tools through tools/list and request an invocation through tools/call [5]. Each call identifies a tool and supplies its arguments. These two inputs support separate checks on permission and parameter validity.

### 2.2 Rule-Based Access Control

A default-deny policy requires explicit permission before a tool can run [1]. The idea predates MCP. Saltzer and Schroeder [7] describe it as the principle of fail-safe defaults. Access depends on permission, and the absence of a rule means refusal. They argue that a mistake in such a design tends to refuse a legitimate request, which users notice quickly. A mistake in a design that lists forbidden actions tends to allow access and may remain unnoticed. NIST firewall guidance [8] applies the same rule to network traffic and recommends blocking traffic that the policy does not expressly permit.

In an allowlist, the presence of a tool establishes whether it is permitted. Parameter validation answers a separate question about whether the supplied arguments meet the tool’s requirements. For example, a calculator may be permitted while a request missing a required operand is invalid. Recording the reason for rejection preserves this distinction.

### 2.3 Session-Level Anomaly Detection

A session groups related calls so that their timing and frequency can be analyzed together [2]. Candidate features include session duration, call count, mean time between requests and the number of distinct tools used. A session label describes the overall behavior. Assigning an anomaly label solely because a request was rejected would conflate behavior with authorization.

### 2.4 Random Forest and Cross-Dataset Generalization

Random Forest combines predictions from multiple decision trees [6]. In supervised binary classification, labeled examples teach the model to distinguish two classes, such as normal and anomalous access behavior [3].

A held-out test split measures performance on unseen observations from the training source. Cross-dataset evaluation examines whether the learned patterns also apply to a different source [4]. This requires consistent feature definitions. For example, a count of distinct API endpoints may overstate operation diversity if several endpoints serve the same function. Comparing that count with the number of distinct MCP tools requires checking what each count represents.

### 2.5 MCP Vulnerabilities and Security Threats

An MCP server connects an AI application to external tools. A malicious tool or a flaw in the server can therefore affect the application. Hou et al. [9] describe 16 threat scenarios for MCP. These threats come from malicious developers, external attackers and malicious users, or from security flaws.

Tool poisoning is one example. Each MCP tool has a text description that the language model reads. In a tool poisoning attack, this description contains malicious instructions. Wang et al. [10] measured the attack with MCPTox, a benchmark built from 45 real MCP servers and 353 tools. In their evaluation of 20 agent settings, the attack succeeded against o1-mini in 72.8% of cases.

Our access layer does not prevent this attack. It can refuse a tool that is not on the allowlist or a request with invalid arguments. It cannot recognize a malicious description of a tool that an administrator has already allowed. Our prototype does not inspect tool descriptions or returned content.

### 2.6 Domain Adaptation

Domain adaptation studies how a model trained on a source domain can perform on a different target domain. Ben-David et al. [11] bound the target error using the source error, the divergence between the two domains and the error of the best single classifier for both. A low source error is therefore not sufficient when the domains differ. Correlation alignment (CORAL) [12] is one adaptation method for unlabeled target data. It transforms the source features so that their covariance matches that of the target.

In our project, API records form the source domain and MCP sessions form the target domain. We apply the model without adaptation and first measure how far the features differ. Six pilot sessions are too few to estimate target covariance for four features reliably. Alignment would also not resolve a difference in meaning, such as a record that aggregates several sessions compared with a single session. Adaptation can be considered in CENG 408 once enough MCP sessions are available.

## 3. Related Work

### 3.1 Access Control and Behavioral Monitoring in MCP

Mishra’s ZT-MCP [1, pp. 4–6] evaluates each invocation against capability and attribute policies. The architecture also verifies tool identity, filters outputs and records activity. Mishra reports that both enforcement modes blocked all four predefined attack categories in an evaluation with 35 runs per condition. This limited set of scenarios makes the result specific to the tested configuration. Our project uses a narrower mechanism for pre-execution checks, combining a configurable default-deny allowlist with parameter validation.

Zhan et al. [2, Table IV] examine how relationships among calls can reveal suspicious behavior. Their AegisMCP detector represents agents, tools, servers and devices in a temporal graph. In a smart-home setting, the detector achieved an AUROC of 0.985 and a session recall of 55.7% at a threshold selected on validation data to target a 2% false-positive rate. These results illustrate how a detector with strong overall ranking performance can still miss anomalous sessions at a particular threshold.

The authors also evaluated Lite-F, a Random Forest classifier built on 19 statistical features. Lite-F achieved higher recall than the graph model at the same false-positive target. Its use of numerical features makes it particularly relevant to our session classifier.

Our Random Forest uses four features, compared with 19 in Lite-F. This choice involves trade-offs. The model cannot use information about the order of calls, their arguments or the relations between tools. Two sessions with the same call count, tool ratio, mean interval and duration receive the same score even if they use tools in a different order. With fewer inputs, each tree also has fewer alternatives at a split, and an error in one feature can have more influence on the result. In our removal experiments, leaving out sequence length alone added 15 missed outliers.

The smaller set also has advantages. All four values can be calculated from tool names and request times in one MCP session, without storing arguments. They have counterparts in the labeled API dataset, and their variance inflation factors stay below 1.04. Fewer features mean fewer definitions to align between the two domains. The published Lite-F results and ours come from different data and labels, so they do not show which feature set is better. Features such as tool transitions have no counterpart in the API dataset and would require labeled MCP data for training.

These studies examine different units of analysis. ZT-MCP evaluates permission at the point of invocation, while AegisMCP draws evidence from interactions over time. Our project keeps per-call decisions separate from session predictions. We use numerical session summaries that can also be derived from API records. Classifier predictions never grant or deny access.

### 3.2 API Behavior Classification and Transfer to MCP

Behbehani et al. [3, Sec. III-D] compared Random Forest and a linear support vector machine for detecting unusual API access behavior. Their initial experiment reported F-scores of 0.9727 and 0.937, respectively. The study provides a precedent for using Random Forest on labeled API behavior. Because training and test observations came from the same source, these scores leave performance on MCP sessions uncertain.

Cantone et al. [4, §3.3.1 and p. 9] examined this source dependence in network intrusion detection. A Random Forest trained on CIC-IDS2017 achieved an F1-score of 99.79% on its held-out split and 25.76% on CSE-CIC-IDS2018. The size of this decline is specific to those network datasets. The experimental design offers a way to distinguish performance within one source from generalization across sources.

### 3.3 Comparison with the Proposed Project

The four studies compared below leave one question open. Can a Random Forest trained on API access records detect anomalous MCP sessions without retraining?

Our project brings these two lines of work together. We trained a Random Forest on labeled API data and evaluated it on held-out API data. Preprocessing that requires fitting used the API training split alone. Evaluation on independently labeled MCP sessions is planned for CENG 408. The model, transformations and feature definitions will remain fixed during that evaluation.

| Study | Main objective | Method | Connection to our project | Key difference |
| --- | --- | --- | --- | --- |
| ZT-MCP [1] | Prevent unauthorized MCP calls | Capability and attribute policies | Both check permissions before execution and log activity. | We use a configurable allowlist and validate tool arguments. |
| AegisMCP [2] | Detect suspicious MCP sessions | GraphSAGE and Lite-F (Random Forest) | Both analyze MCP sessions using numerical features. | Lite-F learns from MCP activity. We train on API records. |
| Open Banking API Security [3] | Identify abnormal API access | Random Forest and linear SVM | Both classify labeled API behavior with Random Forest. | We also apply the saved model to MCP sessions. |
| Cantone et al. [4] | Measure generalization across datasets | Four classifiers, including Random Forest | Both compare performance within and across data sources. | They compare network flows across networks. We compare API and MCP sessions. |
