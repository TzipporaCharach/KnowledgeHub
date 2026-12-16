
from pydantic import BaseModel, Field


class Decision(BaseModel):
    title: str
    description: str
    source: str


class Rule(BaseModel):
    title: str
    description: str
    source: str


class Warning(BaseModel):
    title: str
    description: str
    source: str


class ExtractedKnowledge(BaseModel):
    decisions: list[Decision] = Field(default_factory=list)
    rules: list[Rule] = Field(default_factory=list)
    warnings: list[Warning] = Field(default_factory=list)
