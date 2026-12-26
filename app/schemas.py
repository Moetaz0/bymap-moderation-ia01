from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

Script = Literal["ar", "arabizi", "fr"]


class TextRequest(BaseModel):
    text: str = Field(max_length=2000)
    script: Optional[Script] = None

    @field_validator("text")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be empty")
        return value


class TextResponse(BaseModel):
    label: str
    score: float
    confidence: float
    probabilities: dict[str, float]
    step: str
    reason: str
    needs_review: bool
    script: Script
    script_source: Literal["provided", "detected"]
    model_version: str
