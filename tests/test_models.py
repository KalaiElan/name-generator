import pytest
from pydantic import ValidationError

from app.models.requests import NameRequest


def test_supported_request():
    req = NameRequest.model_validate(
        {"name_type": "business", "count": 5, "constraints": {"industry": "fintech"}}
    )
    assert req.count == 5


def test_rejects_unsupported_category():
    with pytest.raises(ValidationError):
        NameRequest.model_validate({"name_type": "pet", "constraints": {}})


def test_rejects_excessive_count():
    with pytest.raises(ValidationError):
        NameRequest.model_validate({"name_type": "baby", "count": 26, "constraints": {}})
