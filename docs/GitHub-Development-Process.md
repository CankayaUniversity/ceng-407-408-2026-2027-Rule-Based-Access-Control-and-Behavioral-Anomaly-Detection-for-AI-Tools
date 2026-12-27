# GitHub Development Process

## 1. Repository and branch structure

The team developed the desktop application, data preprocessing and transfer experiments on parallel branches. The following summary covers the nine branches of the remote repository on 27 December 2026.

**main**

Pull request #3 merged the updated desktop demo into main (202352e). A subsequent README revision clarified the behavioral analysis section (c10dfc6).

**feature/data-preprocessing**

The branch records preprocessing and statistical analysis, including standardized time units, EDA, correlation, VIF, ablation and model comparisons (84f8ebe).

**feature/mcp-pilot**

The branch contains feature engineering, Random Forest experiments and MCP transfer evaluation. The preprocessing branch was merged into it (0bd54c6), followed by updated transfer analysis (c91f647) and documentation (9928b27).

**feature/core4-pilot-demo**

Core 4 preprocessing, frozen baselines and a pilot demo were added (de8ef05), followed by README documentation (4f8522f).

**experiments/mcp-transfer-evaluation**

The branch documents the transfer pilot, paired session scores and separate local access checks (ee990fc).

**feature/demo and feature/demo-update**

The initial desktop demo (4855c1e) used a separate model based on 60-second windows and was followed by setup documentation (1e24a1e). The updated demo replaced this model with Experiment 9 and added role-based dashboards and policy management (493057d).

**docs/project-documentation**

This branch added the report and Appendix A to the repository (9e29577). Pull request #4 merged it into main on 27 December (6782979).

**fix/github-language-detection**

This branch corrected the language detection settings of the repository. Pull request #5 merged it into main on 27 December (962495a).

## 2. Development timeline

On 14 October 2026, the initial commit created the repository (2a87955). From 15 November to 8 December, the team revised the scope, architecture and evaluation strategy in the README (5897b7e, 3d36b43, 9eea61e, 10d73f9).

From 21 to 23 December, the team created the preprocessing directory, configured the Python environment and implemented data cleaning (5b8621c, a10baa7, c55fda2).

On 24 December, the team compared twelve Random Forest configurations and ran the preliminary transfer evaluation (9abc6dd, a87620f). README revisions on 25 December covered the project objectives, team and formatting (0593f76, 924d004, b976461, a7483fa, 8d835a1).

On 25 and 26 December, the team documented the desktop and Core 4 pilots, merged preprocessing changes and synchronized the pilot branch (0bd54c6, 89e6895). The updated analyses standardized time units, compared model performance and examined the shift from API to MCP data. Project Plan, Section 4 explains why this work took place later than planned.

## 3. Version evolution and rationale

We moved from preprocessing to feature comparisons and then to pilot evaluation because the inputs had to have plausible MCP counterparts. The research rerun uses seconds, while the existing desktop model keeps its minute-based input until CENG 408. Experiment 9 is the provisional candidate because it uses a directly observable request count and missed fewer API validation outliers than Experiment 10.

## 4. Integration and documentation

Pull request #3 merged feature/demo-update into main on 26 December 2026 at 18:43 local time (202352e). The experimental branches retain separate implementations, so the reported analysis must be reproduced with the documented branch and model file. The project Wiki contains the plan, methodology and experiment results. Appendix A contains the mandatory supplement form, and Appendix B lists the dataset licence.

[Project repository](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools)     [Branch history](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/branches/all)     [Project Wiki](https://github.com/CankayaUniversity/ceng-407-408-2026-2027-Rule-Based-Access-Control-and-Behavioral-Anomaly-Detection-for-AI-Tools/wiki)
