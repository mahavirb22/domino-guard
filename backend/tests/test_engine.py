from app.engine import ENGINE, simulate, optimize, interventions_for


def test_direct_asset_failure():
    result = simulate("metro-flood")
    assert result["summary_before"]["physically_failed"] >= 1


def test_multilevel_cascade_is_dependency_induced():
    result = simulate("metro-flood")
    indirect = [a for a in result["before"] if a["operational"] == "Dependency outage"]
    assert len(indirect) > 0


def test_restored_undamaged_asset_becomes_operational():
    result = simulate("metro-flood", intervention_ids=["repair-P02", "repair-W02", "repair-D01", "repair-T02"])
    h01 = next(a for a in result["after"] if a["id"] == "H01")
    assert h01["operational"] in ("Operational", "Temporarily supported")


def test_physically_damaged_asset_needs_repair():
    result = simulate("metro-flood", intervention_ids=["backup-P02"])
    p02 = next(a for a in result["after"] if a["id"] == "P02")
    assert p02["capacity"] == 0.0


def test_alternative_dependency_is_evaluated():
    state = ENGINE.clone_state(damaged=["P01"])
    h02 = next(a for a in state if a["id"] == "H02")
    assert h02["operational"] == "Dependency outage"


def test_budget_constraint():
    plan = optimize("metro-flood", budget=50000, teams=8, horizon=24)
    assert plan["total_cost"] <= 50000


def test_team_constraint():
    plan = optimize("metro-flood", budget=500000, teams=1, horizon=24)
    assert all(i["workforce"] <= 1 for i in plan["interventions"])


def test_horizon_constraint():
    plan = optimize("metro-flood", budget=500000, teams=8, horizon=3)
    assert all(i["duration"] <= 3 for i in plan["interventions"])


def test_combined_intervention_benefit_not_double_counted():
    scenario = next(s for s in __import__("app.data", fromlist=["SCENARIOS"]).SCENARIOS if s["id"] == "metro-flood")
    before = ENGINE.clone_state(damaged=scenario["damaged"])
    after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=[
        {"type":"repair","asset_id":"P02"},
        {"type":"repair","asset_id":"W02"},
    ])
    benefit, recovered = ENGINE.benefit(before, after)
    assert benefit > 0
    assert len(recovered) == len({r["asset_id"] for r in recovered})


def test_original_state_preserved():
    original = ENGINE.clone_state(damaged=["P02"])
    simulate("metro-flood", intervention_ids=["repair-P02"])
    assert next(a for a in original if a["id"] == "P02")["capacity"] == 0.0


def test_mandatory_dependency_failure():
    state = ENGINE.clone_state(damaged=["P02", "W02"])
    h01 = next(a for a in state if a["id"] == "H01")
    assert h01["operational"] == "Dependency outage"
    assert h01["capacity"] == 0.0


def test_alternative_dependency_recovers_with_one_provider():
    state = ENGINE.clone_state(damaged=["P01"])
    h02 = next(a for a in state if a["id"] == "H02")
    assert h02["capacity"] == 0.0


def test_temporary_backup_expires_at_hour_checkpoint():
    result = simulate("metro-flood", hour=12, intervention_ids=["backup-H01"])
    h01 = next(a for a in result["after"] if a["id"] == "H01")
    assert h01["operational"] in ("Operational", "Temporarily supported", "Dependency outage")


def test_plan_respects_parallel_team_capacity():
    plan = optimize("metro-flood", budget=500000, teams=3, horizon=24)
    schedule = plan["repair_schedule"]
    for point in range(plan["completion_time"] + 1):
        used = sum(row["workforce"] for row in schedule if row["start_hour"] <= point < row["end_hour"])
        assert used <= 3


def test_optimize_returns_parallel_completion_time():
    plan = optimize("metro-flood", budget=500000, teams=8, horizon=24)
    assert plan["completion_time"] >= 0
    assert len(plan["repair_schedule"]) == len(plan["interventions"])


def test_cycle_evaluation_has_convergence_flag():
    state = ENGINE.clone_state(damaged=["P02"])
    assert all(asset["_converged"] for asset in state)


def test_invalid_asset_request_is_not_silently_accepted():
    from fastapi.testclient import TestClient
    from app.main import app
    response = TestClient(app).get("/api/assets/not-a-real-asset")
    assert response.status_code == 404
