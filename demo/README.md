# Demo

**CENG 407–408 · Rule-Based Access Control and Behavioral Anomaly Detection for AI Tools**

This local desktop prototype answers two questions about each tool request. **May the tool run?** The MCP server checks the shared policy and arguments. **Does the current activity look unusual?** A Random Forest scores the session after the server responds. A prediction never grants or revokes permission.

[Run locally](#run-locally) · [Sign in](#sign-in) · [Try the demo](#try-the-demo) · [Model and data](#model-and-data) · [Implementation](#implementation) · [Troubleshooting](#troubleshooting)

## Run locally

Use a writable checkout. The commands below start in the repository root on Windows. Install Python with virtual environment support. The model metadata records Python 3.11.9 and scikit-learn 1.9.1. Use an interpreter compatible with all packages in [requirements.txt](requirements.txt).

**PowerShell**

```powershell
cd demo
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe desktop.py
```

**Git Bash on Windows**

```bash
cd demo
py -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe desktop.py
```

If you opened the `demo` folder directly in VS Code, skip `cd demo`. If the Python launcher is unavailable, use `python -m venv .venv`. The first two setup steps after entering the folder are only needed once.

For later launches, double-click [Start.cmd](Start.cmd). It prefers the local virtual environment, then the user's Anaconda installation, then Python on PATH. The client starts the local MCP server automatically on the first request. No separate server terminal, database, API key or GitHub login is required to run the app.

**What the checkout includes.** The GUI, MCP tools, initial policy and sample notes are included. File tools, the calculator and local access controls work without the model assets. To reproduce the analysis panel, follow [Model and data](#model-and-data) before signing in.

## Sign in

1. On a fresh copy, **Set up local access** appears. Enter the **Admin password** first and the **User password** second. Choose two different demo-only passwords, each at least 10 characters after trimming surrounding whitespace. Avoid leading and trailing spaces.
2. Select **Create accounts**. The app returns to **Sign in**. There is no default password or separate username.
3. Choose **User** or **Admin** in **Local account**, enter the matching password and select **Sign in**. Use **Sign out** to switch roles.

| Capability | User | Admin |
| --- | --- | --- |
| Request Console, Live Monitor and Behavior Analysis | Yes | Yes |
| Activity Logs | Current sign-in only | All sessions in this copy |
| Access Policies | Hidden | Can change shared tool rules |

[access.py](access.py) stores a separate random salt and scrypt-derived password hash per role in `local_accounts.json`. It compares the derived value at sign-in. Passwords cannot be displayed by the app. If a teammate already initialized this copy, use the agreed local account or initialize a fresh checkout for a separate demo. Keep existing account files private.

Roles control desktop features. Both roles use the same server policy, including Admin. People with filesystem access can change local files. This is a classroom prototype with local accounts, not an operating-system security boundary.

## Try the demo

Start as **User** with the shipped [policy.json](policy.json). Open **Request Console** or **+ New request**, choose a tool and click **Send request**. The app returns to **Live Monitor**. Check both the decision and the operation output.

| Tool | Input | Initial result |
| --- | --- | --- |
| `calculator` | First number 5, operation +, second number 2 | ALLOW and 7 (possibly displayed as 7.0) |
| `read_file` | `notes.txt` | ALLOW and the text from [notes.txt](demo_files/notes.txt) |
| `write_file` | Sample report | DENY and no file created |

1. Open **Activity Logs** to compare the three requests. **Behavior Analysis** shows the current session prediction if a model is loaded.
2. Sign out, sign in as **Admin**, open **Access Policies**, choose `write_file` and `ALLOW`, then select **Apply rule**. This persists for both roles and takes effect on the next request.
3. Submit the write again. The first successful write creates `demo_files/report.txt`. Read it with `read_file`. A later write can receive ALLOW while reporting that the file already exists. Existing reports are preserved.
4. Restore `write_file` to **DENY** and apply the rule before finishing. **REMOVE** deletes a rule, so default denial applies. Check `git diff -- policy.json` from the demo folder before committing local changes.

**Input limits.** The calculator accepts finite numbers from −1,000,000 through 1,000,000 and supports addition, subtraction, multiplication and division. Division by zero is rejected. Reads are limited to the first 1,024 characters of `notes.txt` or `report.txt`. Writes accept 1–1,024 UTF-8 bytes for `report.txt` only. The engine checks the demo directory and rejects symbolic file links. Missing, invalid or unlisted policies fail closed.

**Optional terminal check.** In Git Bash, from the demo directory, run `./.venv/Scripts/python.exe client.py`. This sends one calculator request through MCP and prints the result. It tests the client and server independently of desktop sign-in and model scoring. With the original policy, expect ALLOW and 7.

## Model and data

The app loads a previously trained model at sign-in. Obtain the trusted project artifacts separately. Place them under `Path.home() / "Desktop" / "mcp_project"` on the computer running the demo. On Windows this is normally `%USERPROFILE%\Desktop\mcp_project`. The current code uses this literal location even if Windows redirects the Desktop folder.

| Relative path under mcp_project | Purpose |
| --- | --- |
| `models/model_config.json` | Supplies the model filename and ordered feature names |
| `models/random_forest.joblib` | Trusted fitted classifier named by the configuration |
| `processed/60s/unscaled/test.csv` | Held-out API traffic windows with feature columns and `behavior_label` |

Load only trusted Joblib files. Sign out and back in after placing the assets. The sidebar reports two independent checks.

- **Random Forest / Connected** means the classifier loaded and successfully predicted a probe row. Live scoring can work without the CSV.
- **test.csv / row count** means the app read the file and selected a sample. The local test file contained 5,697 rows. **Behavior Analysis** compares predictions for five rows per class using seed 407. With labels 0 (Normal) and 1 (Anomalous), this gives ten examples. A 10/10 result describes that sample only.

### How the model was built and applied

The project used labeled API traffic to learn preprocessing, feature engineering and model evaluation. The saved configuration identifies a 300-tree Random Forest with seed 42 trained on unscaled, clock-aligned, nonempty 60-second windows. Training runs outside this desktop project. The API label mapping is provisional, and the model metadata records MCP validation as incomplete.

For each server response, the GUI groups returned calls by MCP session and UTC calendar minute, including denied calls. Let **N** be the number of calls and **S** the number of distinct seconds with at least one call.

| Feature | Calculation | Three calls in one second |
| --- | --- | --- |
| `request_rate` | N / 60 | 0.05 |
| `active_ratio` | S / 60 | 0.0167 |
| `request_intensity` | N / S | 3 |

The GUI orders these columns as specified in the configuration and calls `predict`. It updates immediately using the partial minute. The next UTC minute starts a fresh window. A result on a partial MCP window is exploratory. It does not establish detection accuracy on complete MCP sessions.

## Implementation

| Component | Responsibility |
| --- | --- |
| [desktop.py](desktop.py) | PySide6 screens, background request handling, live trace, data sample and prediction |
| [access.py](access.py) | Local sign-in, role-specific log visibility and policy editing |
| [client.py](client.py) | Queues requests and maintains an MCP connection over standard input and output |
| [server.py](server.py) | Exposes three MCP tools and returns JSON results |
| [engine.py](engine.py) | Reads policy, validates inputs, executes permitted operations and appends audit rows |

The desktop sends each request through a worker so the interface can keep responding. The server checks the policy before executing a tool. The client waits up to 25 seconds for a response. After five idle minutes the connection closes, and a later request starts a new session.

Each row of `activity.csv` records UTC time, session ID, tool, decision, reason and check duration in microseconds. The GUI displays milliseconds. This timing covers policy and argument checks only. Tool output and passwords are excluded from the audit row. Keep accounts, logs, reports, virtual environments and model assets out of commits.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Setup appears again | Confirm you opened the same checkout. Account files belong to each local copy. |
| Sign-in fails | Check the selected role, exact password and keyboard layout. No password recovery screen is provided. |
| Missing Python module or no server response | Launch from a terminal using the same interpreter used for installation. Check the MCP package version and run the terminal check above. |
| Random Forest shows Not connected | Hover over the status for the error. Verify the configuration, model filename and package versions. |
| Scikit-learn version warning | The local smoke test used 1.9.0 with a model saved under 1.9.1. Use the recorded training version for reproducible evaluation. |
| Test data unavailable | Check the CSV path, label column and at least five rows per class. If prediction fails, check the three numerical feature columns. |
| ALLOW but no file content | Inspect the operation result. A file can be missing, unreadable or already present even when policy permits the operation. |
