# QualiGenAI AI Observability Platform 🛡️📊

The **QualiGenAI AI Observability Platform** is an enterprise-grade time-series telemetry collection, financial tracking, and statistical drift analytics hub engineered to monitor distributed Large Language Model (LLM) workloads. Serving as the centralized operational brain for the **QualiGenAI Quality Engineering Ecosystem**, this platform aggregates multi-dimensional telemetry data from both pre-production validation stages and live production runtime environments into a single pane of glass.

---

## 🏗️ Ecosystem Architecture & Core Integration

The platform functions as a unified telemetry aggregator, capturing data across distinct quality engineering boundaries:

1. **Pre-Production Quality Gates (AI Reliability Engine Sync):** Dynamically ingests historical batch evaluation metrics (hallucination indexes, groundedness accuracy, and context retrieval precision) to establish baseline system reliability curves.
2. **Runtime Security Auditing (AI Guardrails Platform Sync):** Intercepts production telemetry sent from runtime proxy firewalls to track policy violations, adversarial jailbreak attempts, and masked PII data layers.
3. **Statistical Drift & Performance Analytics:** Runs continuous, windowed evaluations over time-series traces, calculating rolling **Z-Scores** to catch performance degradation, model drift, or prompt anomalies before they impact end users.

---

## 🚀 Key Features

* **High-Performance Cold/Hot Datastore:** Powered by a local **DuckDB** integration for high-speed, relational OLAP columnar aggregations over millions of structured telemetry records.
* **Token Cost Allocation Engine:** Dynamically calculates precise sub-penny API consumption spend matching custom provider pricing models (`config/pricing.json`) using specialized text encoding boundaries.
* **Real-Time Threshold Alerter Interceptor:** Evaluates ingestion lines on the fly, streaming immediate console logs and routing structured asynchronous webhooks (Slack Markdown Blocks) when system SLAs are breached.
* **Premium Executive UI Engine:** A high-end obsidian dark-mode analytical dashboard built via **Streamlit** utilizing native interactive **Plotly** graphical layers.

---

## 📁 Project Directory Structure

```text
ai-observability-platform/
│
├── .streamlit/
│   └── config.toml             # Global theme overrides (Obsidian Dark Mode)
│
├── app/
│   ├── main.py                 # FastAPI Application Core Engine Hook
│   ├── api/v1/
│   │   ├── telemetry.py        # Ingestion Endpoint & SLA Validator
│   │   └── analytics.py        # Columnar DuckDB Aggregation Endpoints
│   ├── core/
│   │   ├── config.py           # Environment Parameter Mappings
│   │   └── database.py         # DuckDB Table Schemas & Context Managers
│   └── services/
│       ├── cost_calculator.py  # Financial Token Estimation Matrices
│       ├── drift_detector.py   # Statistical Sliding Window Models
│       └── alerter.py          # SLA Threshold Compliance & Webhook Routers
│   └── dashboard/
│       └── app.py              # Premium Visual Performance Client UI
│
├── config/
│   └── pricing.json            # Model Token Price Definition Matrix
└── tests/
    ├── apply_ui_theme.py       # Automated Visual Theme Alignment Tool
    ├── simulate_traffic.py     # Production Telemetry Stream Simulator
    ├── sync_eval_history.py    # Pre-Production Historical Baseline Sync
    └── test_analytics_pipeline.py # E2E Compliance Validation Test Suite