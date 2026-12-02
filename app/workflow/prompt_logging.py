import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PROMPT_LOG_PATH = Path("llm_prompts.jsonl")


def _write(kind: str, submission_id: str, stage: str, iteration: int, **payload: Any) -> None:
    record = {
        "timestamp": datetime.now(UTC).isoformat(),
        "submission_id": submission_id,
        "type": kind,
        "stage": stage,
        "iteration": iteration,
        **payload,
    }
    with PROMPT_LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


def log_prompt(*, submission_id: str, stage: str, iteration: int, prompt: str) -> None:
    _write("prompt", submission_id, stage, iteration, prompt=prompt)


def log_response(*, submission_id: str, stage: str, iteration: int, response: Any) -> None:
    output = response.model_dump() if hasattr(response, "model_dump") else response
    _write("response", submission_id, stage, iteration, response=output)
