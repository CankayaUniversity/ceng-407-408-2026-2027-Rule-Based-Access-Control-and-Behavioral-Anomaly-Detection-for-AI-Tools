# Local access checks

This isolated stdio server uses the [three pilot tools](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/blob/a87620f74ca1c996c523331b0bc1ddc5af21ef11/data_preprocessing/mcp_pilot/server.py) to test the order of permission checks, argument validation and execution. It has no classifier dependency. It does not exercise the desktop application's file tools.

From the repository root with Python 3.12 and the MCP SDK installed:

```sh
python -m pip install mcp==2.4.1
python -m unittest discover -s experiments/access_checks -v
```

The suite runs two test methods. One checks missing and malformed policies. The other sends 39 requests through actual MCP clients and checks the response and audit event for each.

| Expected result | Requests | Examples |
| --- | ---: | --- |
| Allowed | 12 | Signed integers, boundary values, word counts |
| Tool denied | 13 | Wrong profile, missing profile, unknown tool |
| Invalid arguments | 14 | Boolean operand, extra field, blank or oversized text |

The launcher selects a local profile from [policy.json](policy.json). Profiles are test fixtures, not authenticated identities. The server reads the policy at startup. Arithmetic accepts two integers in the inclusive range ±1,000,000. Text must contain a non-whitespace character and at most 1,000 characters.

The audit record separates the policy decision from the execution outcome. It contains a UTC timestamp, session ID, tool, decision, reason, check duration and outcome. The timer measures the policy and argument checks only. The tests use temporary logs and check that no extra fields are recorded.
