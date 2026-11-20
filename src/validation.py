from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator, TypeAdapter

Name = Annotated[str, Field(min_length=3, max_length=10)]
Score = Annotated[int, Field(ge=0)]

Highscores = TypeAdapter(list[tuple[Name, Score]])

class ConfigValidator(BaseModel):
    model_config = ConfigDict(extra="forbid")
    levels: list[int] = Field(min_length=1)
    difficulty: Literal["normal", "cheat"]
    seed: int

    @model_validator(mode="after")
    def validate_levels(self) -> "ConfigValidator":
        for lev in self.levels:
            if lev < 0 or lev > 10:
                raise ValueError("elvel must be < 10 and > 0")
        return self
