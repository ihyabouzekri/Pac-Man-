from typing import Literal, Annotated
from pydantic import BaseModel, Field, TypeAdapter, StrictInt

Name = Annotated[str, Field(min_length=3, max_length=10,
                            pattern=r"^[A-Za-z0-9 ]+$")]
Score = Annotated[StrictInt, Field(ge=0, le=20000)]

Highscores = TypeAdapter(list[tuple[Name, Score]])


class ConfigValidator(BaseModel):
    difficulty: Literal["normal", "cheat"]
    seed: StrictInt
