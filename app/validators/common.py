import re
import unicodedata
from typing import Any

_ALLOWED_NAME = re.compile(r"^[\w\s&'’.-]+$", re.UNICODE)


def _has_only_name_characters(name: str) -> bool:
    # \w excludes combining marks (e.g. Tamil vowel signs), so accept them explicitly.
    stripped = "".join(ch for ch in name if not unicodedata.category(ch).startswith("M"))
    return bool(stripped) and bool(_ALLOWED_NAME.fullmatch(stripped))


def validate_candidate(name: str, constraints: dict[str, Any]) -> list[str]:
    name = name.strip()
    folded = name.casefold()
    violations: list[str] = []

    if not name:
        return ["Name is empty."]
    if not _has_only_name_characters(name):
        violations.append("Contains unsupported symbols.")
    if constraints.get("max_words") and len(name.split()) > constraints["max_words"]:
        violations.append(f"Exceeds the {constraints['max_words']}-word limit.")
    if constraints.get("max_characters") and len(name) > constraints["max_characters"]:
        violations.append(f"Exceeds the {constraints['max_characters']}-character limit.")
    if constraints.get("starts_with") and not folded.startswith(constraints["starts_with"].casefold()):
        violations.append(f"Does not start with '{constraints['starts_with']}'.")
    if constraints.get("ends_with") and not folded.endswith(constraints["ends_with"].casefold()):
        violations.append(f"Does not end with '{constraints['ends_with']}'.")
    for required in constraints.get("must_include", []):
        if required.casefold() not in folded:
            violations.append(f"Does not contain required text '{required}'.")
    for excluded in constraints.get("excluded_words", []):
        if excluded.casefold() in folded:
            violations.append(f"Contains excluded text '{excluded}'.")
    return violations


def validate_candidates(candidates: list[dict[str, Any]], request: dict[str, Any]) -> list[str]:
    violations: list[str] = []
    seen: set[str] = set()
    if len(candidates) < request["count"]:
        violations.append(
            f"Only {len(candidates)} candidates were generated; {request['count']} are required."
        )
    for candidate in candidates:
        name = candidate.get("name", "").strip()
        folded = name.casefold()
        if folded in seen:
            violations.append(f"{name}: duplicate name.")
        seen.add(folded)
        violations.extend(
            f"{name}: {problem}" for problem in validate_candidate(name, request["constraints"])
        )
    return violations
