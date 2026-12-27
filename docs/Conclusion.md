# Conclusion

During CENG 407, we developed a local prototype that combines rule-based tool authorization with advisory behavioral analysis. We also investigated the transfer of API-trained models to MCP sessions. Dataset cleaning, feature analysis and twelve controlled experiments supported Experiment 9 as the provisional candidate. Its API test accuracy was 99.70%, with one missed outlier. The reused test partition and overlapping feature vectors limit the interpretation of this result.

The six-session pilot showed that the saved models can produce predictions from mapped MCP features without retraining. Agreement on five of six sessions is not a measure of detection accuracy. The exploratory study with scripted labels gave no evidence of reliable transfer. The shorter MCP durations and the different aggregation of the two sources remain important limitations. The desktop prototype keeps access decisions separate from behavioral predictions.

In CENG 408, we plan to align the desktop model to seconds, repeat the experiments with multiple seeds and freeze the resulting pipeline. We will then collect independently labeled MCP sessions with a documented procedure and evaluate transfer performance. Access-check overhead and scoring latency will be measured separately. Policy tests and a usability evaluation will complete the assessment.
