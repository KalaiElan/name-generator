import json

from app.models.responses import CandidateBatch, CritiqueReport
from app.workflow.graph import build_workflow
from app.workflow.models import ModelSuite


class SequenceModel:
    def __init__(self, values):
        self.values = iter(values)
        self.prompts = []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        return next(self.values)


def batch(*names):
    return CandidateBatch(
        candidates=[{"name": n, "meaning": "A positive idea.", "rationale": "Clear and memorable."} for n in names]
    )


def review(names, ready):
    return CritiqueReport(
        ready_for_delivery=ready,
        reviews=[{"name": n, "score": 90 - i, "problems": [], "improvement": ""} for i, n in enumerate(names)],
    )


def test_graph_refines_then_returns_valid_names(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    initial = ["Bad Name", "Bold Bears"]
    refined = ["Apex Arrows", "Amber Aces", "Astro Ants"]
    generator = SequenceModel([batch(*initial)])
    critic = SequenceModel([review(initial, False), review(refined, True)])
    refiner = SequenceModel([batch(*refined)])
    models = ModelSuite(
        generator=generator,
        critic=critic,
        refiner=refiner,
    )
    graph = build_workflow(models)
    result = graph.invoke({"request": {
        "name_type": "sports_team", "count": 2, "max_refinement_iterations": 2,
        "constraints": {
            "language": "English",
            "origin": "Tamil",
            "starts_with": "A",
            "max_words": 2,
            "excluded_words": [],
        },
    }, "iteration": 0})
    assert result["iteration"] == 1
    assert [x["name"] for x in result["final_candidates"]] == refined[:2]
    assert result["unresolved_constraints"] == []

    records = [
        json.loads(line)
        for line in (tmp_path / "llm_prompts.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    prompts = [record for record in records if record["type"] == "prompt"]
    responses = [record for record in records if record["type"] == "response"]
    assert [record["stage"] for record in prompts] == [
        "generation",
        "critique",
        "refinement",
        "critique",
    ]
    assert [record["prompt"] for record in prompts] == [
        generator.prompts[0],
        critic.prompts[0],
        refiner.prompts[0],
        critic.prompts[1],
    ]
    for prompt in [*generator.prompts, *critic.prompts, *refiner.prompts]:
        assert "constraints.language as the sole authority" in prompt
        assert "origin and desired_meaning" in prompt
    assert [record["stage"] for record in responses] == [record["stage"] for record in prompts]
    assert [c["name"] for c in responses[0]["response"]["candidates"]] == initial
    assert responses[1]["response"]["ready_for_delivery"] is False
    assert {record["submission_id"] for record in records} == {records[0]["submission_id"]}
