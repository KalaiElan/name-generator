from functools import lru_cache

from fastapi import APIRouter, HTTPException

from app.models.requests import NameRequest, NameType
from app.models.responses import NameResponse

router = APIRouter(prefix="/v1/names", tags=["names"])


@lru_cache
def get_workflow():
    # Import lazily so health checks and the static UI can start even when the
    # model client is temporarily misconfigured.
    from app.config import get_settings
    from app.workflow.graph import build_workflow
    from app.workflow.models import build_model_suite

    return build_workflow(build_model_suite(get_settings()))


@router.post("/generate", response_model=NameResponse)
def generate_names(request: NameRequest) -> NameResponse:
    try:
        result = get_workflow().invoke(
            {"request": request.model_dump(mode="json"), "iteration": 0},
            config={"recursion_limit": 30},
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Name generation failed: {exc}") from exc

    warnings: list[str] = []
    if request.name_type == NameType.BUSINESS:
        warnings.append(
            "Trademark, company-registration, and domain availability were not verified."
        )
    elif request.name_type == NameType.BABY:
        warnings.append(
            "Name meanings and cultural origins should be independently verified."
        )
    elif request.name_type == NameType.SPORTS_TEAM:
        warnings.append("League-name and trademark availability were not verified.")

    names = result["final_candidates"]
    return NameResponse(
        name_type=request.name_type,
        status="complete" if len(names) == request.count else "partial",
        iterations=result["iteration"],
        names=names,
        unresolved_constraints=result["unresolved_constraints"],
        warnings=warnings,
    )
