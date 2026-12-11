#!/usr/bin/env bash
set -euo pipefail

# Run from the root of your cloned DIPS repository.
if [[ ! -d .git && ! -f .git ]]; then
  echo 'Error: run this script from the root of your cloned Git repository.' >&2
  exit 1
fi

# Mobile application (React Native / Expo)
mkdir -p frontend/mobile/src/app/{\(auth\),\(inspector\),\(local-officer\)}
mkdir -p frontend/mobile/src/components/{common,cards,forms,navigation}
mkdir -p frontend/mobile/src/{services,hooks,context,types,constants,utils,styles}
mkdir -p frontend/mobile/assets/{images,icons,fonts} frontend/mobile/tests

# Web application (React / Vite)
mkdir -p frontend/web/public frontend/web/tests
mkdir -p frontend/web/src/pages/{auth,supervisor,admin,observer}
mkdir -p frontend/web/src/components/{common,charts,cards,tables,forms,navigation}
mkdir -p frontend/web/src/{layouts,routes,services,hooks,context,types,constants,utils,styles}
mkdir -p frontend/web/src/assets/{images,icons,fonts}

# Backend (FastAPI / PostgreSQL)
mkdir -p backend/app/api/v1/endpoints
mkdir -p backend/app/{core,authentication,db,models,schemas,services,repositories,middleware,utils}
mkdir -p backend/migrations/versions

# Data and AI
mkdir -p data_pipeline/ingestion/{dengue,rainfall,operational}
mkdir -p data_pipeline/{preprocessing,validation,aggregation,features}
mkdir -p forecasting/{models,training,baselines,uncertainty,evaluation,inference}
mkdir -p decision_engine/{workload,capacity,backlog,replanning,policies,simulation}
mkdir -p decision_engine/optimization/{constraints,solvers}
mkdir -p data/raw/{dengue,rainfall,boundaries}
mkdir -p data/{interim,processed,synthetic,samples,metadata}
mkdir -p artifacts/{models,forecasts,metrics,simulation_results,solver_logs}

# Research, testing and documentation
mkdir -p research/{notebooks,experiments,results,figures}
mkdir -p tests/{unit,integration,performance,end_to_end,fixtures}
mkdir -p docs/{requirements,architecture,api,database,research,setup,meeting_notes,user_manual}
mkdir -p docs/design/{mobile,web}
mkdir -p scripts deployment/{docker,configs} .github/{workflows,ISSUE_TEMPLATE}

# Write starter files only if they do not already exist.
create_file() {
  local path="$1"
  if [[ ! -e "$path" ]]; then
    cat > "$path"
  else
    cat >/dev/null
  fi
}

create_file README.md <<'EOF'
# Dengue Inspection Prioritization System (DIPS)

A decision-support prototype for dengue forecasting, inspection workload estimation, resource allocation and adaptive replanning.

- Mobile: React Native / Expo
- Web: React / Vite
- Backend: FastAPI / PostgreSQL
- Analytics: scikit-learn and OR-Tools

See `docs/setup/` for setup documentation as development progresses.
EOF

create_file CONTRIBUTING.md <<'EOF'
# Contributing

Create task branches from `develop`, commit focused changes, and submit pull requests into `develop`. Keep credentials, restricted data and generated model artifacts out of Git. Review and test changes before merging.
EOF

create_file .env.example <<'EOF'
APP_ENV=development
DATABASE_URL=postgresql+psycopg://dips_user:CHANGE_ME@localhost:5432/dips_db
JWT_SECRET_KEY=CHANGE_ME
EOF
create_file frontend/mobile/.env.example <<'EOF'
EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1
EOF
create_file frontend/web/.env.example <<'EOF'
VITE_API_URL=http://localhost:8000/api/v1
EOF

# Append missing ignore rules once; preserve existing ignore rules.
if ! grep -q '^# DIPS scaffold ignore rules$' .gitignore 2>/dev/null; then
  cat >> .gitignore <<'EOF'

# DIPS scaffold ignore rules
__pycache__/
*.py[cod]
.venv/
venv/
.pytest_cache/
.ruff_cache/
.coverage
node_modules/
.expo/
dist/
build/
web-build/
.env
.env.*
!.env.example
.idea/
.vscode/
.ipynb_checkpoints/
*.db
*.sqlite3
*.joblib
*.pkl
*.h5
*.onnx
*.log
.DS_Store
Thumbs.db
/data/raw/**
!/data/raw/**/
!/data/raw/**/.gitkeep
/data/interim/**
!/data/interim/**/
!/data/interim/**/.gitkeep
/data/processed/**
!/data/processed/**/
!/data/processed/**/.gitkeep
/data/synthetic/**
!/data/synthetic/**/
!/data/synthetic/**/.gitkeep
/artifacts/**
!/artifacts/**/
!/artifacts/**/.gitkeep
EOF
fi

create_file requirements.txt <<'EOF'
fastapi
uvicorn[standard]
pydantic
pydantic-settings
sqlalchemy
psycopg[binary]
alembic
pandas
numpy
scikit-learn
ortools
joblib
PyJWT
pwdlib[argon2]
python-multipart
EOF
create_file requirements-dev.txt <<'EOF'
-r requirements.txt
pytest
pytest-cov
httpx
jupyter
matplotlib
ruff
EOF
create_file pyproject.toml <<'EOF'
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]

[tool.ruff]
target-version = "py311"
line-length = 88
EOF

# Python packages (Alembic migrations will be initialized separately).
while IFS= read -r -d '' dir; do
  if [[ ! -e "$dir/__init__.py" ]]; then
    touch "$dir/__init__.py"
  fi
done < <(find backend/app data_pipeline forecasting decision_engine -type d -print0)
if [[ ! -e backend/__init__.py ]]; then touch backend/__init__.py; fi

# Minimal working backend and health test, after installing dependencies.
create_file backend/app/main.py <<'EOF'
from fastapi import FastAPI

app = FastAPI(title="DIPS API", version="0.1.0")


@app.get("/api/v1/health")
def health_check():
    return {"status": "healthy"}
EOF
create_file tests/integration/test_health.py <<'EOF'
from fastapi.testclient import TestClient
from backend.app.main import app


def test_health_check():
    response = TestClient(app).get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
EOF

# Planned module files: placeholders only, not implementations.
files=(
  backend/app/api/v1/router.py
  backend/app/core/{config,security,permissions}.py
  backend/app/db/{base,session}.py
  backend/app/api/v1/endpoints/{auth,users,areas,forecasts,workload,capacity,backlog,allocations,replanning,scenarios,inspections,approvals,reports,audit_logs,data_import}.py
  data_pipeline/ingestion/dengue/ndcu_loader.py
  data_pipeline/ingestion/rainfall/imerg_loader.py
  data_pipeline/ingestion/operational/operational_loader.py
  data_pipeline/preprocessing/{clean_cases,clean_rainfall,merge_datasets}.py
  data_pipeline/validation/{quality_checks,freshness_checks,leakage_checks}.py
  data_pipeline/aggregation/weekly_aggregation.py
  data_pipeline/features/{case_lags,rainfall_lags,feature_builder}.py
  data_pipeline/pipeline.py
  forecasting/models/gradient_boosting.py
  forecasting/baselines/{last_week,seasonal_naive}.py
  forecasting/training/{split_data,train_model}.py
  forecasting/uncertainty/{quantile_prediction,calibration}.py
  forecasting/evaluation/{metrics,rolling_validation}.py
  forecasting/inference/{model_loader,predictor}.py
  decision_engine/workload/{estimator,demand_scenarios}.py
  decision_engine/capacity/calculator.py
  decision_engine/backlog/manager.py
  decision_engine/optimization/constraints/{capacity,coverage,eligibility}.py
  decision_engine/optimization/solvers/integer_solver.py
  decision_engine/replanning/{assignment_lock,reoptimizer,change_explanation}.py
  decision_engine/policies/{equal_share,risk_only,deterministic,uncertainty_aware}.py
  decision_engine/simulation/{scenario_generator,policy_comparison,ablation_tests}.py
  scripts/{run_data_pipeline,train_forecasting_model,generate_weekly_forecast,run_simulations}.py
  docs/requirements/{functional_requirements,non_functional_requirements,user_roles}.md
  docs/architecture/system_architecture.md
  docs/api/api_contracts.md
  docs/database/database_schema.md
  docs/research/evaluation_plan.md
  docs/setup/installation.md
  data/metadata/{data_dictionary,sources}.md
)
for file in "${files[@]}"; do
  if [[ ! -e "$file" ]]; then
    case "$file" in
      *.py) printf '# TODO: Implement this module.\n' > "$file" ;;
      *) printf '<!-- TODO: Document this module. -->\n' > "$file" ;;
    esac
  fi
done

# Keep empty scaffold directories tracked without touching unrelated folders.
while IFS= read -r -d '' dir; do
  touch "$dir/.gitkeep"
done < <(find frontend backend data_pipeline forecasting decision_engine data artifacts research tests docs scripts deployment .github \
  \( -name node_modules -o -name .git -o -name .expo -o -name __pycache__ -o -name .venv -o -name dist \) -prune -o -type d -empty -print0)

printf '\nDIPS repository scaffold created.\n'
printf 'React Native and React folders are placeholders until their projects are initialized.\n'
printf 'No dependencies were installed; no commit or push was performed.\n'
