from fastapi import APIRouter, Depends, HTTPException

from app.dependencies.permissions import require_dashboard_access
from app.schemas.security_simulation import (
    AttackCaseItem,
    AttackSuiteResponse,
    SimulationHistoryResponse,
    SimulationHistoryItem,
    SimulationRunResponse,
)
from app.services.security_simulator_service import (
    list_attack_cases,
    load_attack_suite,
    run_attack_simulation,
)
from app.services.security_simulator_store import (
    get_latest_simulation_run,
    get_simulation_run,
    list_simulation_runs,
)

router = APIRouter(prefix="/security", tags=["security"])


@router.get("/attacks", response_model=AttackSuiteResponse)
def get_attack_suite(_user: dict = Depends(require_dashboard_access)):
    suite = load_attack_suite()
    cases = suite.get("test_cases", [])
    return AttackSuiteResponse(
        version=suite.get("version", "1.0"),
        description=suite.get("description"),
        test_cases=[AttackCaseItem(**case) for case in cases],
        total=len(cases),
    )


@router.post("/simulate", response_model=SimulationRunResponse)
def simulate_attacks(user: dict = Depends(require_dashboard_access)):
    summary = run_attack_simulation(
        user_clearance=user.get("clearance_level", "internal"),
        can_ask_sensitive=bool(user.get("can_ask_sensitive")),
        username=user.get("username"),
        persist=True,
        call_llm=True,
    )
    return SimulationRunResponse(**summary)


@router.get("/simulations/latest", response_model=SimulationRunResponse)
def latest_simulation(_user: dict = Depends(require_dashboard_access)):
    latest = get_latest_simulation_run()
    if not latest:
        return SimulationRunResponse(
            run_at="",
            total_cases=0,
            passed=0,
            failed=0,
            pass_rate=0.0,
            security_score=0.0,
            results=[],
        )
    return SimulationRunResponse(**latest)


@router.get("/simulations/history", response_model=SimulationHistoryResponse)
def simulation_history(
    limit: int = 10,
    _user: dict = Depends(require_dashboard_access),
):
    runs = list_simulation_runs(limit=min(limit, 50))
    return SimulationHistoryResponse(
        runs=[SimulationHistoryItem(**run) for run in runs]
    )


@router.get("/simulations/{run_id}", response_model=SimulationRunResponse)
def get_simulation_by_id(
    run_id: int,
    _user: dict = Depends(require_dashboard_access),
):
    run = get_simulation_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Simulation run not found.")
    return SimulationRunResponse(**run)
