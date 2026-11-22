from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator, TypeAdapter

Name = Annotated[str, Field(min_length=3, max_length=10)]
Score = Annotated[int, Field(ge=0)]

Highscores = TypeAdapter(list[tuple[Name, Score]])

class ConfigValidator(BaseModel):
    model_config = ConfigDict(extra="forbid")
    difficulty: Literal["normal", "cheat"]
    seed: int
