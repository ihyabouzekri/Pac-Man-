"""Validation rules for the Pac-Man game's data.

Defines the types and models used to validate the JSON configuration file
(`ConfigValidator`) and the saved high scores (`Highscores`) with pydantic.
"""

from typing import Literal, Annotated
from pydantic import BaseModel, Field, TypeAdapter, StrictInt

# A player name: 3 to 10 characters, limited to ASCII letters, digits
# and spaces.
Name = Annotated[str, Field(min_length=3, max_length=10,
                            pattern=r"^[A-Za-z0-9 ]+$")]

# A score: a strict integer (no floats or numeric strings) from 0 to 20000.
Score = Annotated[StrictInt, Field(ge=0, le=30000)]

# Validates a list of ``(name, score)`` pairs, as stored in
# ``pacman_scores.json``. Use ``Highscores.validate_json(text)`` to parse
# and validate a JSON string, which returns a list of
# ``(Name, Score)`` tuples. A `pydantic.ValidationError` is raised if any
# entry is invalid.
Highscores = TypeAdapter(list[tuple[Name, Score]])


class ConfigValidator(BaseModel):
    """Schema of the game's configuration file.

    Instantiate it with the parsed JSON content to validate it, for
    example ``ConfigValidator(**content)``. A `pydantic.ValidationError`
    is raised if a field is missing or has an invalid value. Keys that
    are not listed below are ignored (pydantic's default behavior).

    Attributes:
        difficulty: The play mode, either ``"normal"`` or ``"cheat"``.
            In cheat mode, collisions with ghosts are disabled.
        seed: The seed used to generate the maze of the first level.
            Must be an integer (floats and strings are rejected).
    """
    difficulty: Literal["normal", "cheat"]
    seed: StrictInt
