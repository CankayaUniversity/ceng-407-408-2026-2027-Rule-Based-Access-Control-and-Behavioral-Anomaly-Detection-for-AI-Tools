# Demo

## Rule-Based Access Control and Behavioral Anomaly Detection for AI Tools

Çankaya University  
Department of Computer Engineering  
CENG 407–408 | 2026–2027

## Demo Login Credentials

On first launch, create the local accounts using the following
example credentials.

| Role | Example Password |
|------|------------------|
| Admin | admin12345 |
| User | user123456 |

These credentials are intended for demonstration purposes only.
Do not reuse personal passwords.

## Installation and Setup

Run Start.cmd inside the extracted demo directory. For a clean Windows installation, run these commands in that directory first.

    py -3.11 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

First run creates two local passwords (10+ characters, distinct). Admin sees all local logs, policies and model analysis. User sees only requests from this sign-in. ADM-001 and USR-001 identify shared local demo accounts, not people. Older rows without an ID show Unknown. The application is a local prototype.

## Single data source
[API Access Behaviour Anomaly Dataset](https://www.kaggle.com/datasets/tangodelta/api-access-behaviour-anomaly-dataset), supervised_dataset.csv only. Rebuild using python build_exp9.py followed by the path to that CSV or its containing ZIP. The included exp9 directory already contains the fitted model, manifest and held-out features. Only use trusted model packages.

1,699 records (1,106 normal, 593 outlier). Remove the exported index, 21 duplicates and 4 records missing interval or uniqueness. Stratified 80/20 split with seed 42 gives 1,339 train and 335 test rows. Random Forest, 200 trees, seed 42, scikit-learn 1.9.0. Held-out result 334/335 (221 true negatives, 113 true positives, 1 missed anomaly). The UI draws 12 examples per class using seed 407. Source row is the zero-based index before cleaning. These are aggregate API records, not identified demo users.

## Live session
Send two requests on one connection. The first has no mean interval. Each later request updates the score using elapsed seconds divided by gaps, duration in minutes, call count and distinct tools divided by calls. Denied attempts count. Time is displayed in seconds. No MCP examples train the classifier. Short MCP sessions can differ substantially from aggregate API data. Predictions are exploratory, never permissions or verified MCP accuracy.

Use F1 for page help. Activity Logs and Requests support search and filters. Hover over bars or sample rows to see feature values. Run check_demo.py in the parent folder for isolated integration tests.

## Tool management
Admin > Access Policies > Add tool. Pick Word count, Character count or Uppercase and give the tool a unique name such as word_total. Text is limited to 1024 bytes. The registry is local to this installation (tools.json). New tools default to DENY. Select ALLOW before clicking Create tool to permit the tool. Update rule changes the single global decision. REMOVE removes the explicit permission and restores denial. The tool stays registered. Changes to permissions apply on the next call. Adding a tool restarts the MCP connection on the next request. Restart other open instances to load new definitions.
Live Monitor shows the current connection only. Search, filter by tool or decision, and select a row for its details. Activity Logs retains earlier sessions.

## Request IDs and rules
The current build uses activity.sqlite3. It imports activity.csv and activity_v2.csv once on initial database creation and leaves them untouched. Close older builds before sending requests. A and U are independent persistent sequences for Admin and User. L means archived records without account attribution. C identifies CLI calls. Type the exact request ID into search. The ID is different from the session and account IDs.
All decisions opens submenus for allowed execution outcomes and denied reasons. Unrecorded and Not on allowlist preserve older records without full decision detail.
Add tool includes a permission selector. Create tool saves and closes the form. Cancel creates nothing. Manage rule edits existing permissions.

## Settings
Each local account has a separate preferences file. Change your display name, theme, window mode and keyboard shortcuts in Settings, then Save changes. The role and ID stay fixed. Defaults are Ctrl+N for a request, Ctrl+1 for Live Monitor, Ctrl+L for logs, Ctrl+, for Settings, F11 for full screen and F1 for Help. Tool and rule dialogs have their own F1 help. In an option list use the arrow keys and Enter, or dismiss with Escape, Close or a click outside.

Theme labels are Dark mode and Light mode. Each action offers six preset shortcuts. Previously saved custom keys remain selectable. Windows 11 caption colors follow the selected theme.

Behavior Analysis bars show the predicted class score. Hover for both class scores and the reference label.

## Rule sets and deletion

In Access Policies, open Pending rules. Select a tool and permission and press Stage rule, or use Load JSON with a UTF-8 file up to 256 KB. Example:

```json
{"calculator":"ALLOW","write_file":"DENY"}
```

Each tool can appear once per file. Use REMOVE to restore default denial. Loading another file replaces matching pending entries. Review the preview and press Apply changes to save. Other tools retain their rules. Closing the panel keeps drafts until sign-out. Clear all discards the draft. Changes made outside the preview require a fresh preview before applying.

Select a custom tool and confirm Delete tool to remove the tool and its permission. Past requests stay in Activity Logs. Restart any other running instances to reload the tool list.
