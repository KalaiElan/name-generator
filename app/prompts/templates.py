import json
from typing import Any

_LANGUAGE_RULE = (
    "- Use constraints.language as the sole authority for the language and script of "
    "every candidate name, meaning, and rationale. Use that language's normal writing "
    "system; do not fall back to or mix in another language. Other constraints, including "
    "origin and desired_meaning, describe the requested content and must never override "
    "the output language or script."
)


def generation_prompt(request: dict[str, Any], count: int) -> str:
    return f"""You are a specialist name generator.
Generate exactly {count} diverse candidate names for the selected category.
Request:\n{json.dumps(request, indent=2, ensure_ascii=False)}
Rules:
- The only supported categories are baby, business, and sports_team.
- Satisfy every explicit constraint literally.
- Avoid duplicate and near-duplicate names.
- Give a concise, credible meaning and rationale.
{_LANGUAGE_RULE}
- Do not claim trademark, domain, company-registration, or legal availability.
- Avoid unsupported cultural claims and derogatory references.
Return structured data matching the requested schema."""


def critique_prompt(request: dict[str, Any], candidates: list[dict[str, Any]], violations: list[str]) -> str:
    return f"""Act as a strict name-quality critic. Do not generate replacements.
Request:\n{json.dumps(request, indent=2, ensure_ascii=False)}
Candidates:\n{json.dumps(candidates, indent=2, ensure_ascii=False)}
Hard violations found by application code:\n{json.dumps(violations, indent=2)}
Review category relevance, all soft constraints, pronunciation, memorability,
distinctiveness, credibility of meaning, cultural sensitivity, and similarity.
Score every candidate from 0 to 100. Set ready_for_delivery=false whenever a hard
violation exists or the batch does not contain enough high-quality names.
Keep review text in constraints.language; do not infer its language from other constraints.
{_LANGUAGE_RULE}
Return structured data matching the requested schema."""


def refinement_prompt(
    request: dict[str, Any],
    candidates: list[dict[str, Any]],
    violations: list[str],
    critique: dict[str, Any],
    count: int,
) -> str:
    return f"""Self-refine the complete name list using the supplied feedback.
Request:\n{json.dumps(request, indent=2, ensure_ascii=False)}
Current candidates:\n{json.dumps(candidates, indent=2, ensure_ascii=False)}
Deterministic violations:\n{json.dumps(violations, indent=2)}
Critic feedback:\n{json.dumps(critique, indent=2, ensure_ascii=False)}
Return exactly {count} candidates as a complete replacement batch.
Preserve strong valid candidates, replace weak/invalid candidates, correct every issue,
and never relax a hard constraint.
{_LANGUAGE_RULE}
Return structured data matching the schema."""
