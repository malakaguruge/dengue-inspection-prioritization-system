<div align="center">

# Dengue Inspection Prioritization System (DIPS)

**Uncertainty-Aware Workload Forecasting and Adaptive Team Allocation for Dengue Inspection Planning in Sri Lanka**

A research-driven decision-support system for more informed, feasible and equitable weekly dengue inspection planning.

![Status](https://img.shields.io/badge/status-under%20development-EAB308?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-web-087EA4?style=flat-square&logo=react&logoColor=white)
![React Native](https://img.shields.io/badge/React_Native-mobile-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-database-4169E1?style=flat-square&logo=postgresql&logoColor=white)

**Group 12 · ICT 321-2 · Uva Wellassa University of Sri Lanka**

[Overview](#overview) · [Features](#key-features) · [Architecture](#system-architecture) · [Setup](#getting-started) · [Research](#research-and-evaluation) · [Team](#project-team)

</div>

---

## Overview

DIPS is an academic research and software development project designed to support public health officials in Sri Lanka when planning weekly dengue prevention inspections. It combines historical dengue case notifications, rainfall data and operational information to forecast reported cases, estimate inspection workload and recommend how limited team-hours should be allocated across reporting areas.

Rather than treating a dengue case forecast as an inspection plan, DIPS accounts for uncertainty, overdue inspections, available staff, minimum service coverage and unexpected disruptions. Planning supervisors remain responsible for approving or overriding recommendations.

> **Project status:** Repository scaffold established; core functionality is under development. This is a research prototype, not an operational public health system. The features and evaluation outcomes described below are planned unless explicitly marked as implemented.

## Problem statement

Public health inspection teams have limited time and resources, while inspection needs vary across areas and weeks. A planning approach based solely on predicted dengue cases may overlook existing backlogs, routine coverage requirements and sudden changes in staffing.

DIPS addresses four planning challenges:

| Challenge | Proposed response |
| --- | --- |
| Reported cases do not directly measure inspection workload | Convert forecasts into configurable estimates of visits and team-hours. |
| Risk-only allocation can neglect areas with lower reported case counts | Account for overdue work and minimum routine service coverage. |
| Point forecasts hide uncertainty | Generate low, central and high case forecasts with a calibrated prediction interval. |
| Staffing or workload can change after a plan is approved | Recalculate remaining work while preserving completed assignments and explaining changes. |

## Project objectives

- Build a reproducible data pipeline for weekly dengue and rainfall observations.
- Forecast next-week reported dengue cases and quantify prediction uncertainty.
- Estimate inspection demand and available team-hours using configurable operational parameters.
- Recommend feasible resource allocations under capacity, eligibility and coverage constraints.
- Support adaptive replanning when staffing, backlog or other planning inputs change.
- Provide a web dashboard for planning supervisors and a mobile application for inspectors.
- Evaluate the proposed planning method against simpler allocation policies in controlled simulations.

## Key features

| Module | Planned capabilities |
| --- | --- |
| Data management | Data ingestion, weekly aggregation, reporting-area alignment, data quality checks and freshness tracking. |
| AI forecasting | Gradient-boosted quantile predictions, seasonal baselines and calibrated prediction intervals. |
| Workload estimation | Routine visits, case-based demand, pending inspections and required team-hours. |
| Resource optimization | Capacity-constrained allocation, area eligibility, travel allowances, minimum coverage and shortage reporting. |
| Adaptive replanning | Preserve completed assignments, recalculate remaining work and explain changes after disruptions. |
| Scenario simulation | What-if analysis, policy comparison and reproducible operational scenarios. |
| Web dashboard | Forecasts, workload analysis, resource allocation, inspection management, approvals and reports. |
| Mobile application | View approved assignments and record completed or missed inspections. |
| Security and oversight | Authentication, role-based authorization, approval and override records, and audit logging. |

Authorized local-officer incident reporting is a proposed extension, subject to requirements validation and scope approval. Verified reports would be considered by a planning supervisor before affecting inspection assignments.

## System architecture

DIPS uses a modular monorepo architecture. The React web application and React Native mobile application are independent clients that communicate with the same FastAPI backend. The forecasting and decision engines are independent Python packages so they can be tested and evaluated without the application interface.

```mermaid
flowchart TD
    N[Weekly dengue notifications] --> DP[Data pipeline]
    R[NASA GPM IMERG rainfall] --> DP
    DP --> F[Forecasting engine]
    F --> P[(PostgreSQL)]
    O[Operational inputs] --> API[FastAPI backend]
    API --> W[Workload estimation]
    P -->|Stored forecasts| API
    W --> OPT[Integer optimization]
    OPT --> RE[Adaptive replanning]
    OPT --> API
    RE --> API
    API --> P
    WEB[React web dashboard] <-->|REST API| API
    MOB[React Native mobile app] <-->|REST API| API
    SIM[Scenario simulator] -.-> OPT
```

Models are intended to be trained offline and versioned. Weekly forecasts are generated and stored rather than retraining the model or recalculating all forecasts on every API request. The backend coordinates data access, planning requests, approvals and audit records.

### Planning workflow

1. **Collect:** Import dengue case notifications, rainfall and operational inputs.
2. **Forecast:** Predict next-week reported cases with low, central and high estimates.
3. **Estimate:** Convert demand into inspection visits and team-hours, including backlog.
4. **Allocate:** Recommend feasible assignments using available capacity and planning constraints.
5. **Approve:** Allow a planning supervisor to review, approve or override the plan.
6. **Adapt:** Replan unfinished work after disruptions and report changes or shortages.

## Technology stack

| Layer | Selected / planned technologies |
| --- | --- |
| Mobile application | React Native, Expo, TypeScript |
| Web application | React, Vite, TypeScript |
| Backend and API | Python 3.11+, FastAPI, Pydantic |
| Database and migrations | PostgreSQL, SQLAlchemy, Alembic |
| Data engineering | pandas, NumPy |
| Machine learning | scikit-learn, gradient boosting, quantile regression |
| Mathematical optimization | Google OR-Tools, integer linear programming |
| Research and visualization | Jupyter Notebook, Matplotlib |
| Authentication | JWT and role-based access control (planned) |
| Testing and code quality | pytest, Ruff; frontend tests to be configured |
| Version control and automation | Git, GitHub, GitHub Actions (planned) |

## Repository structure

```text
dengue-inspection-prioritization-system/
├── frontend/
│   ├── mobile/                 # React Native / Expo mobile application
│   │   ├── src/app/            # Role-based routes
│   │   ├── src/components/
│   │   ├── src/services/
│   │   ├── assets/
│   │   └── tests/
│   └── web/                    # React / Vite web application
│       ├── public/
│       ├── src/pages/          # Supervisor, admin, observer and auth
│       ├── src/components/
│       ├── src/layouts/
│       ├── src/services/
│       └── tests/
├── backend/                    # FastAPI backend and database integration
│   ├── app/
│   │   ├── api/v1/endpoints/
│   │   ├── authentication/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   └── services/
│   └── migrations/
├── data_pipeline/              # Ingestion, preprocessing and features
├── forecasting/                # ML training, baselines and inference
├── decision_engine/            # Workload, optimization and replanning
│   ├── workload/
│   ├── capacity/
│   ├── backlog/
│   ├── optimization/
│   ├── replanning/
│   ├── policies/
│   └── simulation/
├── data/                       # Datasets, samples and metadata
├── artifacts/                  # Generated models, forecasts and metrics
├── research/                   # Notebooks, experiments and results
├── tests/                      # Unit, integration and performance tests
├── docs/                       # Requirements, design and research docs
├── scripts/                    # Setup and analytical entry points
├── deployment/                 # Future deployment configuration
├── .github/                    # Workflow and issue-template directories
├── .env.example
├── .gitattributes
├── .gitignore
├── CONTRIBUTING.md
├── requirements.txt
├── requirements-dev.txt
└── pyproject.toml
```

## User roles

| Role | Planned responsibilities |
| --- | --- |
| Planning supervisor | Review forecasts, configure workload and capacity, generate plans, compare scenarios, approve or override recommendations. |
| Public Health Inspector (PHI) | View own approved assignments and record completion or inability to complete. |
| Administrator | Manage accounts, reporting areas, data imports and audit records. |
| Observer | View authorized forecasts, plans and reports without modifying them. |
| Data ingestion service | Import observations with restricted system permissions. |
| Authorized local officer (proposed) | Submit potential hazards for verification, subject to scope approval. |

## Data sources and forecasting

| Data | Source / provenance | Intended use |
| --- | --- | --- |
| Weekly dengue cases | [National Dengue Control Unit](https://www.dengue.health.gov.lk/) and [Epidemiology Unit](https://www.epid.gov.lk/) reports | Target values and historical case features. |
| Daily rainfall | [NASA GPM IMERG](https://gpm.nasa.gov/data/imerg) | Weekly rainfall totals, rolling totals and lagged rainfall features. |
| Operational records | Approved anonymized aggregates, if available; otherwise clearly labelled synthetic inputs | Team capacity, visit duration, overdue work and coverage rules. |

The project targets at least three years of matched weekly observations at district or Regional Director of Health Services (RDHS) level, subject to data availability and quality. The model predicts **reported cases**, not individual infections or household-level dengue risk.

The planned forecasting approach uses gradient-boosted trees with quantile loss, chronological training/validation/testing and calibration on validation data. Last-week and seasonal-naive forecasts provide reference baselines. The nominal prediction interval is 80%; actual coverage and interval width will be measured on held-out data.

## Decision engine

### Workload estimation

The workload proxy separates epidemiological predictions from operational planning. For each reporting area and demand scenario:

```text
Estimated visits = routine visits + (case multiplier × predicted cases) + backlog
Required team-hours = estimated visits × average team-hours per visit
```

The parameters are configurable assumptions until supported by real inspection records. The low, central and high case forecasts generate corresponding workload scenarios.

### Resource optimization

The proposed integer optimization model allocates team-hour blocks to eligible areas and minimizes weighted unmet work across demand scenarios, with penalties for overdue work and unnecessary changes to existing assignments. It respects available capacity, eligibility, travel allowances and approved minimum routine service rules. When a feasible plan cannot be produced, the system must flag the conflict and show the shortage rather than silently relaxing constraints.

### Adaptive replanning

When staff availability or backlog changes, completed assignments remain locked. The remaining work is optimized again, with a summary of changes and any new shortfalls for supervisor review. No automatic field dispatch is permitted.

## Getting started

### Prerequisites

- Git and Git Bash (Windows), or a Bash-compatible terminal
- Python 3.11 or later
- Node.js LTS and npm for the frontend development phase
- PostgreSQL for database integration

### 1. Clone the repository

Copy the HTTPS clone URL from the repository's **Code** menu on GitHub and use it in the command below.

```bash
git clone "REPLACE_WITH_REPOSITORY_HTTPS_URL"
cd dengue-inspection-prioritization-system
git switch develop
```

The repository is private during development, so collaborators must have accepted their invitations. The original scaffold script is retained at `scripts/setup-dips.sh` for reference; team members do not need to run it after cloning.

### 2. Set up Python

From the repository root, create an isolated virtual environment.

**Windows (Git Bash):**

```bash
py -3.11 -m venv .venv
source .venv/Scripts/activate
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the development dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

Dependency versions are not yet pinned in the starter scaffold. The team should lock tested versions as the environments are validated.

### 3. Prepare environment variables

```bash
cp .env.example .env
```

The example file contains placeholder settings for `APP_ENV`, `DATABASE_URL` and `JWT_SECRET_KEY`. Replace placeholders with local values when database and authentication integration is implemented. Never commit actual credentials or private `.env` files.

### 4. Start the starter backend

```bash
python -m uvicorn backend.app.main:app --reload
```

| Local endpoint | Purpose |
| --- | --- |
| [http://localhost:8000/docs](http://localhost:8000/docs) | Interactive Swagger API documentation |
| [http://localhost:8000/redoc](http://localhost:8000/redoc) | API reference |
| [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health) | Starter health-check endpoint |

Expected health response:

```json
{"status": "healthy"}
```

The starter health endpoint does not require a running database. PostgreSQL schema creation, Alembic migrations, authentication and full API routes are part of the development phase.

### 5. Run the starter test

In another terminal with the virtual environment activated:

```bash
python -m pytest
```

### 6. Frontend and analytics development

The `frontend/mobile/` and `frontend/web/` folders are currently scaffolds. Expo and Vite projects must be initialized by the respective developers while preserving the existing folder structure. Once `package.json` files and runnable entry points are committed, frontend start instructions will be added here.

The data ingestion, forecasting, optimization and simulation modules also contain planned entry points and placeholders. They are not executable end-to-end pipelines until implemented. See [setup documentation](docs/setup/installation.md) for details as development progresses.

## Research and evaluation

The research contribution is a reproducible comparison of planning policies under uncertainty, limited capacity, backlog, coverage rules and disruptions. Forecasting and resource allocation individually are established techniques; this study focuses on their integration into weekly inspection planning and the measurable effect of the proposed policy.

### Comparison policies

| Policy | Description |
| --- | --- |
| Equal-share | Distribute available capacity using an equal-share rule. |
| Risk-only | Prioritize areas using predicted case burden. |
| Deterministic optimization | Optimize using a central workload estimate. |
| Proposed uncertainty-aware policy | Consider demand scenarios, overdue work, coverage constraints and replanning penalties. |

All policies will be compared on identical scenario inputs. Ablation studies will remove the backlog term and the uncertainty scenarios separately to assess their contribution.

### Acceptance targets

| Metric / test | Proposed target |
| --- | --- |
| Forecast evaluation | At least 12 held-out weekly forecasts; report MAE, interval coverage and width against both baselines. |
| Forecast transparency | Verify required area, date, uncertainty, freshness and input provenance labels on at least 30 outputs. |
| Allocation feasibility | At least 30 held-out operational scenarios; respect configured constraints when feasible and flag infeasibility. |
| Weighted unmet workload | Target at least 10% lower mean worst-case weighted unmet workload than the risk-only policy under equal capacity. |
| Replanning | Test 10 scripted staffing/backlog disruptions; target recomputation and explanation within 10 seconds on a student laptop, preserving completed assignments. |

These are research targets, **not achieved performance claims**. Actual results, including any unmet targets, will be reported after evaluation. Simulation seeds, model versions, dataset metadata, solver logs and evaluation notebooks will support reproducibility.

## Development roadmap

| Period | Planned focus |
| --- | --- |
| Weeks 1–2 | Requirements, repository setup, data audit and feasibility checkpoint. |
| Weeks 3–4 | Data pipeline, baseline forecasts and gradient-boosted model. |
| Weeks 5–6 | Prediction interval calibration, workload estimation and optimization. |
| Weeks 7–8 | Scenario simulation, application integration and adaptive replanning. |
| Weeks 9–10 | System testing, research evaluation, documentation and demonstration. |

The week-two checkpoint assesses data quality, matching geography and research feasibility. The evaluation scope may be revised if usable records cannot be obtained.

## Git workflow and contributions

This repository uses a shared development branch and task-based feature branches.

```mermaid
flowchart LR
    F[feature / fix branches] -->|Pull request and review| D[develop]
    D -->|Tested release| M[main]
```

1. Update the development branch and create a task branch:

   ```bash
   git switch develop
   git pull --ff-only origin develop
   git switch -c feature/your-task-name
   ```

2. Implement the feature and run the relevant tests.
3. Commit and push your changes:

   ```bash
   git add .
   git commit -m "feat: describe your change"
   git push -u origin feature/your-task-name
   ```

4. Open a pull request into `develop` and request a team review.
5. Merge tested, reviewed releases into `main`.

Use focused commits with descriptive prefixes such as `feat:`, `fix:`, `docs:`, `test:` and `chore:`. See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution policy. Never force-push shared branches or include credentials, restricted datasets or generated model binaries in commits.

## Privacy, safety and limitations

- Use aggregate data for forecasting; no individual patient prediction or household-level risk classification.
- Clearly identify synthetic operational inputs and distinguish them from observed data.
- Obtain authorization before using non-public operational records; do not commit sensitive datasets or credentials to Git.
- Require human approval for recommended plans and record the reasons for overrides.
- Report uncertainty, missing inputs, infeasibility and capacity shortfalls transparently.
- Treat the system as a planning aid, not a diagnostic tool or an autonomous dispatch system.
- Controlled simulations cannot establish real inspection demand, actual cost savings or a reduction in dengue incidence. Operational deployment would require additional validation with relevant health authorities.

## Documentation

The following files are maintained as project documentation locations; some are currently starter placeholders.

| Document | Location |
| --- | --- |
| Functional requirements | [docs/requirements/functional_requirements.md](docs/requirements/functional_requirements.md) |
| Non-functional requirements | [docs/requirements/non_functional_requirements.md](docs/requirements/non_functional_requirements.md) |
| User roles | [docs/requirements/user_roles.md](docs/requirements/user_roles.md) |
| System architecture | [docs/architecture/system_architecture.md](docs/architecture/system_architecture.md) |
| API contracts | [docs/api/api_contracts.md](docs/api/api_contracts.md) |
| Database schema | [docs/database/database_schema.md](docs/database/database_schema.md) |
| Evaluation plan | [docs/research/evaluation_plan.md](docs/research/evaluation_plan.md) |
| Data dictionary | [data/metadata/data_dictionary.md](data/metadata/data_dictionary.md) |
| Data sources | [data/metadata/sources.md](data/metadata/sources.md) |
| Installation guide | [docs/setup/installation.md](docs/setup/installation.md) |

## Project team

**Group 12 — ICT 321-2 Independent Study Project**  
Department of Information and Communication Technology  
Faculty of Technological Studies  
Uva Wellassa University of Sri Lanka · 2023/2024 Batch

| Team members |
| --- |
| K.A.N.P. Perera |
| W.M.D.H. Chathumina |
| B.G. Sahan Malaka |
| M.G.N.N. Bandara |
| U. Thaksala Madhuwantha |

**Project supervisor:** Mr. W. P. D. Sathsara

## License and academic use

This repository is maintained for academic research and development. No open-source license has been selected at this stage. Access, redistribution and future deployment should follow the applicable university, project-team and data-provider requirements.

---

<div align="center">

**DIPS · Data-driven planning for dengue prevention**

Developed by Group 12 at Uva Wellassa University of Sri Lanka.

</div>
