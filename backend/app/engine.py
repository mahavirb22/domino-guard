from copy import deepcopy
from itertools import combinations
from time import perf_counter

from .data import ASSETS, DEPENDENCIES, CATEGORIES, SCENARIOS

DEFAULT_WEIGHTS = {key: value[1] for key, value in CATEGORIES.items()}


class SimulationEngine:
    def __init__(self):
        self.assets = deepcopy(ASSETS)
        self.dependencies = deepcopy(DEPENDENCIES)

    def clone_state(self, assets=None, damaged=None, interventions=None, hour=0):
        state = deepcopy(assets if assets is not None else self.assets)
        for asset in state:
            asset["operational"] = "Operational"
            asset["capacity"] = asset["max_capacity"]
            asset["condition"] = "Undamaged"
        if damaged:
            for asset in state:
                if asset["id"] in damaged:
                    asset["condition"] = "Damaged"
                    asset["operational"] = "Physically failed"
                    asset["capacity"] = 0.0
        if interventions:
            for intervention in interventions:
                self._apply_intervention(state, intervention, hour)
        converged = self._evaluate(state, hour)
        for asset in state:
            asset["_converged"] = converged
        return state

    def _apply_intervention(self, state, intervention, hour):
        target = intervention.get("asset_id")
        kind = intervention.get("type", "repair")
        asset = next((a for a in state if a["id"] == target), None)
        if not asset:
            return
        if kind == "repair":
            asset["condition"] = "Repaired"
            asset["operational"] = "Operational"
            asset["capacity"] = asset["max_capacity"]
        elif kind == "backup":
            if asset["condition"] in ("Damaged", "Under repair"):
                return
            asset["operational"] = "Temporarily supported"
            asset["capacity"] = min(asset["capacity"] or 0.5, asset["max_capacity"] * 0.7)
            asset["backup"] = True
            asset["backup_hours"] = max(asset["backup_hours"], intervention.get("duration_hours", 12))

    def _evaluate(self, state, hour):
        assets_by_id = {a["id"]: a for a in state}
        dependents = {}
        for dep in self.dependencies:
            dependents.setdefault(dep["to"], []).append(dep)

        for _ in range(len(state) + 2):
            changed = False
            for asset in state:
                if asset["condition"] in ("Damaged", "Under repair"):
                    continue
                deps = dependents.get(asset["id"], [])
                if not deps:
                    continue

                mandatory = [d for d in deps if d["type"] == "mandatory"]
                alternatives = [d for d in deps if d["type"] == "alternative"]
                explanations = []
                satisfied = True
                capacity = asset["max_capacity"]

                for dep in mandatory:
                    provider = assets_by_id[dep["from"]]
                    provider_capacity = provider["capacity"]
                    if provider_capacity <= 0:
                        satisfied = False
                        explanations.append(f"{dep['from']} is unavailable")
                    else:
                        capacity = min(capacity, provider_capacity)

                if alternatives:
                    alt_capacity = max((assets_by_id[d["from"]]["capacity"] for d in alternatives), default=0)
                    if alt_capacity <= 0:
                        satisfied = False
                        explanations.append("No alternative provider is available")
                    else:
                        capacity = min(capacity, alt_capacity)

                if not satisfied:
                    new_operational = "Dependency outage"
                    new_capacity = 0.0
                elif capacity < 1.0:
                    new_operational = "Degraded"
                    new_capacity = capacity
                elif asset["operational"] == "Temporarily supported":
                    new_operational = "Temporarily supported"
                    new_capacity = asset["capacity"]
                else:
                    new_operational = "Operational"
                    new_capacity = 1.0

                if (asset["operational"], asset["capacity"]) != (new_operational, new_capacity):
                    asset["operational"] = new_operational
                    asset["capacity"] = new_capacity
                    asset["dependency_explanation"] = "; ".join(explanations) if explanations else "Dependencies satisfied"
                    changed = True
            if not changed:
                break
        else:
            return False

        # Backup support expires after the asset-specific or intervention-specific countdown.
        for asset in state:
            if asset["operational"] == "Temporarily supported" and asset["backup_hours"] <= hour:
                asset["operational"] = "Dependency outage"
                asset["capacity"] = 0.0
        return True

    def state_summary(self, state):
        counts = {}
        for asset in state:
            counts[asset["operational"]] = counts.get(asset["operational"], 0) + 1
        direct = sum(asset["condition"] in ("Damaged", "Under repair") for asset in state)
        indirect = counts.get("Dependency outage", 0)
        return {
            "total_assets": len(state),
            "operational": counts.get("Operational", 0),
            "degraded": counts.get("Degraded", 0),
            "temporarily_supported": counts.get("Temporarily supported", 0),
            "physically_failed": counts.get("Physically failed", 0),
            "dependency_outage": indirect,
            "direct_physical_failures": direct,
        }

    def benefit(self, before, after, weights=None):
        weights = weights or DEFAULT_WEIGHTS
        total = 0.0
        recovered = []
        before_by_id = {a["id"]: a for a in before}
        for asset in after:
            old = before_by_id[asset["id"]]
            improvement = max(0.0, asset["capacity"] - old["capacity"])
            if improvement > 0:
                weight = weights.get(asset["category"], 4)
                total += asset["importance"] * weight * improvement
                recovered.append({"asset_id": asset["id"], "name": asset["name"], "capacity_gain": round(improvement, 3)})
        return round(total, 3), recovered


ENGINE = SimulationEngine()


def simulate(scenario_id, hour=0, intervention_ids=None, weights=None):
    scenario = next((s for s in SCENARIOS if s["id"] == scenario_id), None)
    if scenario is None:
        raise KeyError(scenario_id)
    before = ENGINE.clone_state(damaged=scenario["damaged"], hour=hour)
    interventions = []
    for intervention_id in intervention_ids or []:
        intervention = next((i for i in interventions_for(scenario_id) if i["id"] == intervention_id), None)
        if intervention:
            interventions.append(intervention)
    after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=interventions, hour=hour)
    benefit, recovered = ENGINE.benefit(before, after, weights)
    return {
        "scenario": scenario,
        "hour": hour,
        "before": before,
        "after": after,
        "summary_before": ENGINE.state_summary(before),
        "summary_after": ENGINE.state_summary(after),
        "weighted_recovery": benefit,
        "recovered_services": recovered,
        "explanations": [
            f"{item['name']} gained {round(item['capacity_gain'] * 100)}% service capacity"
            for item in recovered
        ],
    }


def interventions_for(scenario_id=None):
    damaged_scenarios = set()
    scenario = next((s for s in SCENARIOS if s["id"] == scenario_id), None) if scenario_id else None
    damaged = scenario["damaged"] if scenario else []
    result = []
    for asset in ASSETS:
        if not damaged or asset["id"] in damaged:
            result.append({
                "id": f"repair-{asset['id']}", "type": "repair", "asset_id": asset["id"],
                "name": f"Repair {asset['name']}", "cost": asset["repair_cost"],
                "duration": asset["repair_duration"], "workforce": asset["workforce"],
            })
        if asset["backup"] and (not damaged or asset["id"] not in damaged):
            result.append({
                "id": f"backup-{asset['id']}", "type": "backup", "asset_id": asset["id"],
                "name": f"Activate backup for {asset['name']}", "cost": 12000,
                "duration": 2, "workforce": 1,
            })
    return result


def optimize(scenario_id, budget, teams, horizon, weights=None, method="exact"):
    scenario = next((s for s in SCENARIOS if s["id"] == scenario_id), None)
    if scenario is None:
        raise KeyError(scenario_id)
    before = ENGINE.clone_state(damaged=scenario["damaged"])
    candidates = interventions_for(scenario_id)
    feasible = [i for i in candidates if i["cost"] <= budget and i["workforce"] <= teams and i["duration"] <= horizon]
    def schedule(items):
        running = []
        result = []
        clock = 0
        available_team_count = teams
        for item in sorted(items, key=lambda i: i["duration"]):
            start = 0
            while True:
                concurrent = [entry for entry in running if entry["end"] > start]
                used = sum(entry["item"]["workforce"] for entry in concurrent)
                if used + item["workforce"] <= teams:
                    break
                start = min(entry["end"] for entry in running if entry["end"] > start)
            end = start + item["duration"]
            running.append({"end": end, "item": item})
            result.append({"id": item["id"], "asset_id": item["asset_id"], "name": item["name"],
                           "start_hour": start, "end_hour": end, "workforce": item["workforce"]})
            clock = max(clock, end)
        return result, clock
    if len(feasible) <= 10 and method == "exact":
        started = perf_counter()
        best_ids = []
        best_benefit = -1.0
        best_cost = 0
        best_duration = 0
        for size in range(len(feasible) + 1):
            for combo in combinations(feasible, size):
                cost = sum(i["cost"] for i in combo)
                schedule_rows, duration = schedule(list(combo))
                if cost > budget or duration > horizon:
                    continue
                after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=list(combo))
                benefit, _ = ENGINE.benefit(before, after, weights)
                if benefit > best_benefit:
                    best_benefit, best_ids = benefit, [i["id"] for i in combo]
                    best_cost = cost
                    best_duration = duration
        elapsed = perf_counter() - started
        method_used = "exact"
    else:
        started = perf_counter()
        selected, remaining = [], list(feasible)
        cost = 0
        while remaining:
            ranked = []
            for candidate in remaining:
                trial = selected + [candidate]
                trial_schedule, trial_duration = schedule(trial)
                after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=trial)
                benefit, _ = ENGINE.benefit(before, after, weights)
                trial_cost = sum(i["cost"] for i in trial)
                if trial_cost <= budget and trial_duration <= horizon:
                    ranked.append((benefit, candidate))
            if not ranked:
                break
            benefit, chosen = max(ranked, key=lambda item: (item[0], -item[1]["cost"]))
            if benefit <= ENGINE.benefit(before, ENGINE.clone_state(damaged=scenario["damaged"], interventions=selected), weights)[0]:
                break
            selected.append(chosen)
            cost += chosen["cost"]
            remaining.remove(chosen)
        elapsed = perf_counter() - started
        best_ids = [i["id"] for i in selected]
        best_benefit = ENGINE.benefit(before, ENGINE.clone_state(damaged=scenario["damaged"], interventions=selected), weights)[0]
        best_cost = cost
        _, best_duration = schedule(selected)
        method_used = "greedy"

    chosen = [i for i in feasible if i["id"] in best_ids]
    after = ENGINE.clone_state(damaged=scenario["damaged"], interventions=chosen)
    benefit, recovered = ENGINE.benefit(before, after, weights)
    repair_schedule, completion_time = schedule(chosen)
    return {
        "method": method_used,
        "interventions": chosen,
        "repair_schedule": repair_schedule,
        "weighted_recovery": benefit,
        "recovered_services": recovered,
        "total_cost": sum(i["cost"] for i in chosen),
        "remaining_budget": budget - sum(i["cost"] for i in chosen),
        "completion_time": completion_time,
        "summary_after": ENGINE.state_summary(after),
        "execution_time_ms": round(elapsed * 1000, 3),
    }
