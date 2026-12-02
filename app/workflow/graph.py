from typing import Any, Literal
from uuid import uuid4

from langgraph.graph import END, START, StateGraph

from app.prompts.templates import critique_prompt, generation_prompt, refinement_prompt
from app.validators.common import validate_candidate, validate_candidates
from app.workflow.models import ModelSuite
from app.workflow.prompt_logging import log_prompt, log_response
from app.workflow.state import WorkflowState


def _dump(value: Any) -> dict[str, Any]:
    return value.model_dump() if hasattr(value, "model_dump") else dict(value)


def build_workflow(models: ModelSuite):
    def generate(state: WorkflowState) -> dict[str, Any]:
        request = state["request"]
        target = min(request["count"] + 5, 30)
        submission_id = uuid4().hex
        prompt = generation_prompt(request, target)
        log_prompt(
            submission_id=submission_id,
            stage="generation",
            iteration=0,
            prompt=prompt,
        )
        result = models.generator.invoke(prompt)
        log_response(
            submission_id=submission_id, stage="generation", iteration=0, response=result
        )
        return {
            "candidates": [_dump(item) for item in result.candidates],
            "iteration": 0,
            "submission_id": submission_id,
        }

    def evaluate(state: WorkflowState) -> dict[str, Any]:
        violations = validate_candidates(state["candidates"], state["request"])
        prompt = critique_prompt(state["request"], state["candidates"], violations)
        log_prompt(
            submission_id=state["submission_id"],
            stage="critique",
            iteration=state["iteration"],
            prompt=prompt,
        )
        result = models.critic.invoke(prompt)
        log_response(
            submission_id=state["submission_id"],
            stage="critique",
            iteration=state["iteration"],
            response=result,
        )
        return {"hard_violations": violations, "critique": _dump(result)}

    def refine(state: WorkflowState) -> dict[str, Any]:
        request = state["request"]
        target = min(request["count"] + 5, 30)
        prompt = refinement_prompt(
            request,
            state["candidates"],
            state["hard_violations"],
            state["critique"],
            target,
        )
        iteration = state["iteration"] + 1
        log_prompt(
            submission_id=state["submission_id"],
            stage="refinement",
            iteration=iteration,
            prompt=prompt,
        )
        result = models.refiner.invoke(prompt)
        log_response(
            submission_id=state["submission_id"],
            stage="refinement",
            iteration=iteration,
            response=result,
        )
        return {
            "candidates": [_dump(item) for item in result.candidates],
            "iteration": iteration,
        }

    def route(state: WorkflowState) -> Literal["refine", "finalize"]:
        passed = not state["hard_violations"] and state["critique"]["ready_for_delivery"]
        if passed or state["iteration"] >= state["request"]["max_refinement_iterations"]:
            return "finalize"
        return "refine"

    def finalize(state: WorkflowState) -> dict[str, Any]:
        request = state["request"]
        reviews = {
            review["name"].casefold(): review for review in state["critique"].get("reviews", [])
        }
        valid: list[dict[str, Any]] = []
        seen: set[str] = set()
        for candidate in state["candidates"]:
            folded = candidate["name"].strip().casefold()
            if folded in seen or validate_candidate(candidate["name"], request["constraints"]):
                continue
            seen.add(folded)
            review = reviews.get(folded, {})
            valid.append(
                {
                    **candidate,
                    "score": int(review.get("score", 0)),
                    "constraint_status": "passed",
                }
            )
        valid.sort(key=lambda item: item["score"], reverse=True)
        final = valid[: request["count"]]
        unresolved: list[str] = []
        if len(final) < request["count"]:
            unresolved.append(
                f"Only {len(final)} fully valid names could be returned from the requested "
                f"{request['count']}."
            )
        if state["hard_violations"] and state["iteration"] >= request["max_refinement_iterations"]:
            unresolved.extend(state["hard_violations"])
        return {"final_candidates": final, "unresolved_constraints": unresolved}

    builder = StateGraph(WorkflowState)
    builder.add_node("generate", generate)
    builder.add_node("evaluate", evaluate)
    builder.add_node("refine", refine)
    builder.add_node("finalize", finalize)
    builder.add_edge(START, "generate")
    builder.add_edge("generate", "evaluate")
    builder.add_conditional_edges(
        "evaluate", route, {"refine": "refine", "finalize": "finalize"}
    )
    builder.add_edge("refine", "evaluate")
    builder.add_edge("finalize", END)
    return builder.compile()
