# DominoGuard

**Restore One. Recover Many.**

DominoGuard is a hackathon-ready, simulation-only infrastructure dependency and recovery optimizer. It models a fictional 32-asset city, propagates dependency outages, tests counterfactual interventions, and compares resource-constrained recovery strategies.

## Technology

- React, TypeScript, Vite
- FastAPI, Pydantic, NetworkX
- SQLAlchemy dependencies and pytest
- Recharts and Lucide icons

## Run locally

### Backend

```powershell
cd domino-guard\backend
python -m venv ..\.venv
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation: http://127.0.0.1:8000/docs

### Frontend

```powershell
cd domino-guard\frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal, usually http://localhost:5173.

## Test

```powershell
cd domino-guard\backend
..\.venv\Scripts\python.exe -m pytest -q
```

## API examples

```json
POST /api/simulate
{"scenario_id":"metro-flood","hour":0,"intervention_ids":[]}
```

```json
POST /api/recovery/optimize
{"scenario_id":"metro-flood","budget":250000,"teams":8,"horizon":24,"method":"exact"}
```

## Architecture

```mermaid
flowchart LR
  UI[React dashboard] --> API[FastAPI REST API]
  API --> Simulation[Disaster and cascading engine]
  Simulation --> Graph[Dependency evaluation]
  API --> Recovery[What-if and recovery engine]
  Recovery --> Optimizer[Exact / greedy optimizer]
  Simulation --> Impact[Impact assessment]
  Impact --> UI
```

## Algorithm summary

The dependency engine evaluates assets in bounded fixed-point passes. Mandatory dependencies must remain available, alternative dependencies require at least one provider, and capacity is propagated from upstream assets. Interventions clone the current state before simulation, so original scenarios remain unchanged.

Small candidate sets use exact enumeration of feasible combinations. Larger sets use marginal-benefit greedy selection. The greedy approach is explicitly heuristic and may not reach a global optimum.

## Known limitations

- Demonstration-only fictional data
- Live parallel scheduling is deterministic but does not model road travel or crew-specific availability
- No live incident feeds or authentication
- Not validated for real emergency operations
