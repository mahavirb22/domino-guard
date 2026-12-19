from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .data import ASSETS, DEPENDENCIES, SCENARIOS
from .engine import ENGINE, simulate, optimize, interventions_for

app = FastAPI(title="DominoGuard API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SimulateRequest(BaseModel):
    scenario_id: str
    hour: int = Field(default=0, ge=0, le=12)
    intervention_ids: list[str] = Field(default_factory=list)
    weights: dict[str, float] | None = None


class OptimizeRequest(BaseModel):
    scenario_id: str
    budget: int = Field(default=250000, ge=0)
    teams: int = Field(default=8, ge=1)
    horizon: int = Field(default=24, ge=1)
    weights: dict[str, float] | None = None
    method: str = "exact"


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "DominoGuard", "simulation_only": True}


@app.get("/api/assets")
def assets(category: str | None = None, zone: str | None = None):
    result = ASSETS
    if category:
        result = [a for a in result if a["category"] == category]
    if zone:
        result = [a for a in result if a["zone"] == zone]
    return {"assets": result, "count": len(result)}


@app.get("/api/assets/{asset_id}")
def asset_detail(asset_id: str):
    asset = next((a for a in ASSETS if a["id"] == asset_id), None)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    incoming = [d for d in DEPENDENCIES if d["to"] == asset_id]
    outgoing = [d for d in DEPENDENCIES if d["from"] == asset_id]
    return {"asset": asset, "dependencies": incoming, "dependents": outgoing}


@app.get("/api/dependencies")
def dependencies():
    return {"dependencies": DEPENDENCIES}


@app.get("/api/scenarios")
def scenarios():
    return {"scenarios": SCENARIOS}


@app.get("/api/scenarios/{scenario_id}")
def scenario_detail(scenario_id: str):
    scenario = next((s for s in SCENARIOS if s["id"] == scenario_id), None)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return {"scenario": scenario}


@app.post("/api/simulate")
def run_simulation(request: SimulateRequest):
    try:
        return simulate(request.scenario_id, request.hour, request.intervention_ids, request.weights)
    except KeyError:
        raise HTTPException(status_code=404, detail="Scenario not found")


@app.post("/api/recovery/what-if")
def what_if(request: SimulateRequest):
    try:
        return simulate(request.scenario_id, request.hour, request.intervention_ids, request.weights)
    except KeyError:
        raise HTTPException(status_code=404, detail="Scenario not found")


@app.post("/api/recovery/optimize")
def recovery_optimize(request: OptimizeRequest):
    try:
        return optimize(request.scenario_id, request.budget, request.teams, request.horizon, request.weights, request.method)
    except KeyError:
        raise HTTPException(status_code=404, detail="Scenario not found")


@app.post("/api/recovery/compare")
def compare(request: OptimizeRequest):
    try:
        optimized = optimize(request.scenario_id, request.budget, request.teams, request.horizon, request.weights, "exact")
        scenario = next(s for s in SCENARIOS if s["id"] == request.scenario_id)
        before = ENGINE.clone_state(damaged=scenario["damaged"])
        cheapest = []
        cheapest_remaining = [i for i in interventions_for(request.scenario_id)
                              if i["cost"] <= request.budget and i["workforce"] <= request.teams and i["duration"] <= request.horizon]
        cheapest_remaining.sort(key=lambda i: i["cost"])
        cost = 0
        for item in cheapest_remaining:
            if cost + item["cost"] <= request.budget:
                cheapest.append(item)
                cost += item["cost"]
        cheapest_after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=cheapest)
        cheapest_benefit, _ = ENGINE.benefit(before, cheapest_after, request.weights)

        critical = []
        critical_remaining = [i for i in interventions_for(request.scenario_id)
                              if i["cost"] <= request.budget and i["workforce"] <= request.teams and i["duration"] <= request.horizon]
        critical_remaining.sort(key=lambda i: next((a["importance"] for a in ASSETS if a["id"] == i["asset_id"]), 0), reverse=True)
        cost = 0
        for item in critical_remaining:
            if cost + item["cost"] <= request.budget:
                critical.append(item)
                cost += item["cost"]
        critical_after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=critical)
        critical_benefit, _ = ENGINE.benefit(before, critical_after, request.weights)

        return {
            "optimized": optimized,
            "cheapest": {"interventions": cheapest, "weighted_recovery": cheapest_benefit,
                         "summary_after": ENGINE.state_summary(cheapest_after)},
            "criticality": {"interventions": critical, "weighted_recovery": critical_benefit,
                            "summary_after": ENGINE.state_summary(critical_after)},
        }
    except StopIteration:
        raise HTTPException(status_code=404, detail="Scenario not found")


@app.get("/api/interventions")
def interventions(scenario_id: str | None = None):
    return {"interventions": interventions_for(scenario_id)}


@app.get("/api/reports/{report_id}")
def report(report_id: str):
    scenario = next((s for s in SCENARIOS if s["id"] == report_id), None)
    if not scenario:
        raise HTTPException(status_code=404, detail="Report not found")
    return {"report_id": report_id, "scenario": scenario, "limitations": [
        "Fictional data only",
        "Not validated for live emergency response",
        "Sequential repair schedule",
    ]}
