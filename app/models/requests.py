from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class NameType(str, Enum):
    BABY = "baby"
    BUSINESS = "business"
    SPORTS_TEAM = "sports_team"


class Constraints(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    language: str = Field(default="English", min_length=1, max_length=40)
    style: list[str] = Field(default_factory=list, max_length=8)
    max_words: int | None = Field(default=None, ge=1, le=5)
    max_characters: int | None = Field(default=None, ge=2, le=50)
    starts_with: str | None = Field(default=None, max_length=20)
    ends_with: str | None = Field(default=None, max_length=20)
    must_include: list[str] = Field(default_factory=list, max_length=8)
    excluded_words: list[str] = Field(default_factory=list, max_length=20)
    easy_to_pronounce: bool = True

    # Baby names
    gender: str | None = Field(default=None, max_length=40)
    origin: str | None = Field(default=None, max_length=80)
    desired_meaning: str | None = Field(default=None, max_length=200)
    sibling_names: list[str] = Field(default_factory=list, max_length=10)
    unisex: bool | None = None

    # Business names
    industry: str | None = Field(default=None, max_length=100)
    product_or_service: str | None = Field(default=None, max_length=200)
    target_audience: str | None = Field(default=None, max_length=150)
    brand_personality: list[str] = Field(default_factory=list, max_length=8)
    geographic_association: str | None = Field(default=None, max_length=100)

    # Sports team names
    sport: str | None = Field(default=None, max_length=80)
    city_or_region: str | None = Field(default=None, max_length=100)
    mascot: str | None = Field(default=None, max_length=100)
    colors: list[str] = Field(default_factory=list, max_length=8)
    tone: str | None = Field(default=None, max_length=80)

    @field_validator("style", "must_include", "excluded_words", "sibling_names", "brand_personality", "colors")
    @classmethod
    def clean_lists(cls, value: list[str]) -> list[str]:
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in value:
            text = item.strip()
            if text and text.casefold() not in seen:
                cleaned.append(text)
                seen.add(text.casefold())
        return cleaned


class NameRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name_type: NameType
    count: int = Field(default=10, ge=1, le=25)
    constraints: Constraints = Field(default_factory=Constraints)
    max_refinement_iterations: int = Field(default=3, ge=0, le=5)

    @model_validator(mode="after")
    def category_fields_are_relevant(self) -> "NameRequest":
        c = self.constraints
        if self.name_type == NameType.BABY and not (c.gender or c.origin or c.desired_meaning):
            return self
        if self.name_type == NameType.BUSINESS and not (c.industry or c.product_or_service):
            return self
        if self.name_type == NameType.SPORTS_TEAM and not (c.sport or c.city_or_region):
            return self
        return self
