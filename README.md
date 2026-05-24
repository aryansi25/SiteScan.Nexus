# 🛡️ SiteScan.Nexus

> **Autonomous AIOps and SRE Observability Command Center.**
> An intelligent, auto-diagnostic incident management platform designed to automate alert correlation, triage logs, audit git deployments, and synthesize actionable root cause analysis (RCA) postmortems in real-time.

---

## 🚀 Live Demo

Watch the SiteScan.Nexus walkthrough on YouTube: **[INSERT YOUTUBE LINK HERE]**

The video walkthrough covers the following incident troubleshooting pathways:
- **Scenario A (Database Pool Exhaustion)**: Isolation of SQLAlchemy connection bottlenecks and automated capacity hot-scaling.
- **Scenario B (Bad Code Deployment)**: Code change regression detection, NameError isolation in python auth modules, and automated git rollback mitigation.
- **Scenario C (Third-Party API Degradation)**: Network time-out circuit-tripping and automated fallback provider failover routing.

---

## 💡 Core Features

| Feature | Sub-system | SRE Benefit |
| :--- | :--- | :--- |
| **Autonomous SRE Agent** | Heuristic & LLM Diagnostic Mesh | Replaces manually drafted postmortems with instantaneous, formatted RCAs. |
| **Telemetry Parsing** | Log-analysis Regex Engines | Automatically isolates exceptions, filenames, and function frames from stack traces. |
| **Incident RCA Automation** | Correlation Engine | Cross-references alerts with Git commit histories to detect recent deployments. |
| **Playbook Generation** | Remediation Orchestrator | Delivers copyable, ready-to-run Shell/Kubectl/Git mitigation playbooks. |

*   **Autonomous SRE Agent Logic**: Automatically guides multi-phase investigations, analyzing system states step-by-step.
*   **Automated Telemetry Parsing**: Extracts critical exceptions and alerts from log streams without string escaping anomalies.
*   **Incident RCA Automation**: Pinpoints failing files, line numbers, and root causes while generating step-by-step resolution timelines.

---

## ⚙️ Getting Started

Follow these instructions to spin up the command center in your local environment.

### Prerequisites

Ensure you have Python 3.10+ installed. Install project dependencies:

```bash
pip install -r requirements.txt
```

### 1. Launching the Observability Console

SiteScan.Nexus provides a unified dashboard serving the front-end interface and the SRE API backend. Start the server using:

```bash
python app.py
```

Open **[http://localhost:8501](http://localhost:8501)** in your web browser to access the control center.

> **Note**: Alternatively, for an instant static preview, you can open [index.html](file:///C:/Users/aryan/Desktop/ai-instant/index.html) directly in your browser.

### 2. Running the Telemetry Test Harness

We have included a test suite to verify the telemetry engine and scenario structures:

```bash
python run_tests.py
```

---

## 🧪 Testing & Validation

SiteScan.Nexus includes an automated testing suite ([run_tests.py](file:///C:/Users/aryan/Desktop/ai-instant/run_tests.py)) designed to ensure data integrity across all observability streams. 

The test harness systematically validates:
1. **Scenario Integrity**: Checks that all hackathon scenarios (Scenario A, B, and C) are loaded and populate complete metadata blocks.
2. **Telemetry Metric Formats**: Verifies metrics (latency, error rates) are formatted correctly for UI parsing.
3. **Log Parsing Safety**: Scans for unescaped characters or formatting issues in exception stack traces.
4. **Playbook Command Auditing**: Audits the remediation scripts to ensure they contain valid executable triggers (e.g., `kubectl`, `git`, `curl`, `rollback`).

---

## 🛠️ Built With

*   **Python 3.10+** — Powering the core AIOps Agent and SRE diagnostic heuristics.
*   **FastAPI & Uvicorn** — Delivering lightweight, high-performance streaming API endpoints.
*   **Tailwind CSS** — Styled for high visual clarity, utilizing a SaaS layout with responsive elements.
*   **Chart.js** — Visualizing real-time telemetry sparklines and metrics.
*   **Autonomous Diagnostic Engine** — Multi-phase reasoning and LLM fallback pipelines (Gemini / OpenAI).

---

## 📄 License & Acknowledgments

This is a solo-authored project created for the **[Insert Hackathon Name]** hackathon.

*Developed with 🛡️ by a solo hacker aiming to eliminate alert fatigue and manual incident triage.*
