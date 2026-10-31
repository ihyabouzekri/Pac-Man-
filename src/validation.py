from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class ConfigValidator(BaseModel):
    model_config = ConfigDict(extra="forbid")
    levels: list[int] = Field(min_length=1)
    lives:int
    difficulty:Literal["normal", "hardcore"]
    seed:int

    @model_validator(mode="after")
    def validate_levels(self) -> "ConfigValidator":
        for lev in self.levels:
            if lev < 0 or lev > 10:    
                raise ValueError("elvel must be < 10 and > 0")
        return self