from typing import Any, TypedDict


class WorkflowState(TypedDict, total=False):
    request: dict[str, Any]
    candidates: list[dict[str, Any]]
    hard_violations: list[str]
    critique: dict[str, Any]
    iteration: int
    submission_id: str
    final_candidates: list[dict[str, Any]]
    unresolved_constraints: list[str]
