*This project has been created as part of the 42 curriculum by abouanan, ibouzekr.*

# Pac-Man: Ghosts! More ghosts!

## Description

**Pac-Man** is a complete, playable recreation of the 1980 Namco arcade classic, written in **Python 3.10+** with an object-oriented, modular architecture and **pygame-ce** as the graphical library.

The goal of the project is to build a polished game (main menu, game view, pause, game-over and victory screens) that is:

- **Configurable** through a JSON file that supports comments.
- **Robust**: any error (missing file, invalid value, missing key, generator failure, corrupted highscore file) is handled with a clear message and never a Python traceback.
- **Procedurally generated**: mazes come from an external **A-Maze-ing** package (assigned from another group, used as-is).
- **Persistent**: a top-10 highscore system saved to disk.
- **Testable**: a `cheat` difficulty makes Pac-Man untouchable so reviewers can explore every feature without dying.
- **Deployable**: packaged and published on a public gaming platform (itch.io / Steam) as a free, unlisted build.

### Overview of the gameplay

- The player starts in the middle of the maze with **3 lives**.
- Pacgums (small dots) fill most corridors; **super-pacgums** sit in the 4 corners.
- **4 ghosts** start in the 4 corners and chase the player.
- Eating a super-pacgum makes ghosts **edible** for a short time; eaten ghosts respawn in their corner after a delay.
- A level is won when every pacgum is eaten. The game has **at least 10 levels**, each with a time limit.
- Score and lives carry over between levels.

### Game loop

```
Main Menu → Start Game → Win or Lose → Enter name for highscore → Main Menu
```

---

## Instructions

### Requirements

- Python **3.10 or later**
- [**uv**](https://docs.astral.sh/uv/) (package and virtual-environment manager)
- **pygame-ce** (installed automatically by uv)
- **commentjson** (reads the JSON config with comments, installed automatically by uv)
- **pydantic** (validates the config and the highscores, installed automatically by uv)
- The assigned **A-Maze-ing** package (installed as-is, never modified)
- `flake8` and `mypy` for linting (installed automatically by uv)

### Installation

```bash
make install
```

This uses **uv** to create the virtual environment and install all dependencies (pygame-ce, the A-Maze-ing package, linters).

### Running

```bash
make run
# or, without make:
uv run -m src config.json
```

The program takes **exactly one argument**: a JSON configuration file. Any other usage prints a clear usage message and exits cleanly.

### Makefile rules

| Rule          | Description                                                                                                                                  |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| `install`     | Install project dependencies with uv.                                                                                                        |
| `run`         | Run the game (`uv run -m src config.json`).                                                                                                  |
| `debug`       | Run the game under Python's debugger (`pdb`).                                                                                                |
| `clean`       | Remove temporary files and caches (`__pycache__`, `.mypy_cache`, ...).                                                                       |
| `lint`        | `flake8 .` and `mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs`         |

### Controls

| Action                          | Input                                                                    |
|---------------------------------|--------------------------------------------------------------------------|
| Move                            | **Arrow keys** (up, down, left, right)                                   |
| Pause / Resume                  | **Mouse click** (pause button in game, resume button in the pause menu)  |
| Menu navigation                 | **Mouse click** on the menu buttons                                      |
| Name entry (highscore)          | **Keyboard**: letters, digits, `Backspace`. **Mouse click** on the save button to validate. |

---

## Configuration

The game is configured through a JSON file passed on the command line. It has **three keys**: `levels`, `difficulty` and `seed`. Everything else (maze size, lives, scoring, time limit, speeds) is fixed inside the game (see [Implementation](#implementation)).

### Format

- Standard JSON, **plus comments**: lines starting with `#` are ignored (the file is read with `commentjson`).
- The file is validated with **pydantic** (`ConfigValidator` in `validation.py`).
- The three keys are **required**, and **unknown keys are rejected**.
- If the file is invalid, the game stops with the message `invalid format on config file`.
- The configuration may be modified during the defense.

### Keys

| Key          | Type         | Required | Description                                                                                       |
|--------------|--------------|----------|---------------------------------------------------------------------------------------------------|
| `levels`     | list of int  | yes      | Level numbers played **in order**. At least one entry, each between `0` and `10`. Use 10 entries (for example `1` to `10`) to get the 10 levels asked by the subject. |
| `difficulty` | string       | yes      | `"normal"` for a regular game, `"cheat"` to make Pac-Man untouchable.                              |
| `seed`       | int          | yes      | Seed used to generate the maze of the first level.                                                 |

### Level numbers

The number of a level in `levels` sets two things:

- **Ghost speed**: `1 + 0.25 × level number` cells per second, so higher numbers are harder.
- **Maze generation**: a level numbered `0` or `1` is generated with the config `seed` (same maze every time). Levels numbered above `1` get a random maze.

The HUD shows this number as the current level.

### Difficulty

| Value      | Behavior                                                                                   |
|------------|--------------------------------------------------------------------------------------------|
| `"normal"` | Regular game, no cheats. This is what a normal player should use.                           |
| `"cheat"`  | Cheat mode for peer review: Pac-Man is **untouchable**, ghosts never take a life.          |

With the `cheat` difficulty a reviewer can play through every level and test pacgums, super-pacgums, the timer, level progression, the victory screen and the highscores without being interrupted by a game over.

### Example

```
# Pac-Man configuration
{
    # Level numbers, played in order (0 to 10). Higher = faster ghosts.
    "levels": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],

    # "normal" or "cheat"
    "difficulty": "normal",

    # Seed of the first level's maze
    "seed": 42
}
```

> Standard JSON does not allow comments, so `commentjson` strips them before the file is parsed.

---

## Highscore

### How it works

- Scores are stored in the **JSON file `pacman_scores.json`**, as a list of `[name, score]` pairs:

  ```json
  [["Alice", 12400], ["Bob", 9800], ["Carol", 7300]]
  ```

- Only the **top 10** entries are kept, sorted by score (highest first).
- Highscores are **loaded at game start**. A new entry is added when the player validates their name after a win or a loss, and the **top 10 are written to disk when the player quits** (closing the window or clicking *Exit*).
- After a game ends, the player types a name with the keyboard and **clicks the save button** with the mouse.
- The top 10 is displayed from the **main menu** (*View Highscores*).

### Validation rules

- **Name**: from **3 to 10 characters**, **letters and digits only** (the save button is ignored while the name is shorter than 3 characters).
- **Score**: a **non-negative integer**.

### Robustness

The system handles a missing file (created on demand), an empty or corrupted file, an invalid format, invalid entries (dropped), and write errors (reported without crashing). File access always uses context managers.

### Why this design

A plain JSON file is human-readable, needs no extra dependency, and is easy to inspect and reset during peer review. The `[[name, score], ...]` format is compact and maps directly onto a Python list of pairs, which keeps loading, validating, sorting, and truncating to the top 10 simple and easy to test.

---

## Maze Generation

Mazes are **not generated by this project**. We use the **A-Maze-ing** package assigned to us from another group, **as-is and unmodified**. It is re-installed during peer review, so our code adapts to its interface, not the opposite.

- The package lives in the **`maze_generator/`** directory and is imported as **`mazegenerator`**.
- `levels.py` creates the maze with `MazeGenerator(seed=..., size=(17, 17), perfect=False)` and reads the result from its `.maze` attribute.
- **`perfect=False`** gives a maze with loops, which produces Pac-Man-compatible corridors.
- The maze is a **2D list of integers**. Each value is a bitmask of the walls of the cell: `1` = north, `2` = east, `4` = south, `8` = west. A cell with value `15` is closed on all sides and never gets a pacgum.
- The maze size is fixed to **17 × 17** cells.
- **Seed**: a level numbered `0` or `1` uses the `seed` from the config (default usage `42`); levels numbered above `1` use seed `0`, which gives a random maze.

From the generated maze the game places:

- the **player** in the middle cell (`width // 2`, `height // 2`),
- **4 ghosts**, one in each corner,
- **super-pacgums** in the 4 corners,
- **pacgums** on about **50 %** of the other cells (chosen at random for each level).

---

## Implementation

### Technical summary

- **Language & quality**: Python 3.10+, `flake8`-compliant, type-hinted and checked with `mypy`, PEP 257 docstrings.
- **Graphics & input**: **pygame-ce** handles the window (1600 × 1800), drawing and events. The player moves with the arrow keys; menus, pause and highscore saving use mouse clicks; the name is typed on the keyboard.
- **Game loop**: `__main__.py` runs the event loop at 60 FPS. `Game` is a state machine: `MENU`, `GAME`, `PAUSE`, `SCORES`, `INSTR`, `WIN`, `LOSE`.
- **Levels**: one `Level` object is created per level from the `levels` list of the config. When all pacgums are eaten the next level starts; after the last one the player wins. Score and lives are kept between levels.
- **End of a level**: the level is **won** when every pacgum is eaten. The game is **lost** when the 110 s timer runs out or the last life is lost.
- **Pause**: clicking the pause button stops the game. The time spent in pause is not counted in the level timer.
- **HUD**: score, lives, current level and remaining time.

### Fixed game parameters

| Parameter                              | Value                                   |
|----------------------------------------|-----------------------------------------|
| Maze size                              | 17 × 17 cells (65 px per cell)          |
| Lives                                  | 3                                       |
| Time limit per level                   | 110 seconds                             |
| Player speed                           | 4 cells per second                      |
| Ghost speed                            | `1 + 0.25 × level number` cells/second  |
| Pacgum                                 | +1 point                                |
| Super-pacgum                           | +5 points                               |
| Eaten ghost                            | +20 points                              |
| Ghosts edible after a super-pacgum     | 8 seconds                               |
| Eaten ghost waits in its corner        | 3 seconds, then chases again            |
| Player untouchable after being hit     | 5 seconds                               |
| Contact with a ghost                   | distance between centers ≤ 0.5 cell     |

### Player

The player moves **smoothly between cells**. Arrow keys store the next direction, which is applied at the next cell center when no wall blocks it. Reversing is allowed at any time. Walls are checked with the bitmask of the maze cell. When a chasing ghost touches the player, one life is lost and the player respawns in the middle of the maze. Losing the last life ends the game.

### Ghosts

There are 4 ghosts with three modes:

- **chase**: the ghost follows a **BFS** shortest path (`bfs.py`) toward its own target cell (see below). Only the next 4 steps of the path are used, and the path is recomputed when it is empty.
- **frightened** (8 s after a super-pacgum): the ghost runs away from the player toward the corner farthest from Pac-Man, and can be eaten.
- **eaten**: the ghost goes back to its corner, waits 3 seconds, then returns to chase mode.

| Ghost  | Starting corner | Chase target                                           |
|--------|-----------------|--------------------------------------------------------|
| Red    | top-left        | Pac-Man's cell                                         |
| Pink   | top-right       | 4 cells ahead of Pac-Man                               |
| Blue   | bottom-left     | 4 cells behind Pac-Man                                 |
| Orange | bottom-right    | 4 cells ahead horizontally and 4 behind vertically     |

### Cheat mode

With `"difficulty": "cheat"` the ghost collision check that takes a life is skipped, so Pac-Man is untouchable.

---

## General Software Architecture

### Repository layout

```
.
├── Makefile
├── README.md
├── pyproject.toml          # uv project file and dependencies
├── config.json             # Example configuration (seed, difficulty)
├── .gitignore
├── graphics/               # Graphical assets (images) used by the game
├── maze_generator/         # Assigned A-Maze-ing package (from another group, unmodified)
├── project_management/     # Planning and project-management documents
├── packaging/              # Packaging script/spec for itch.io / Steam
└── src/
    ├── __main__.py         # Entry point (uv run -m src): window loop, events, saves highscores on quit
    ├── engine.py           # Gameplay engine: moves entities, collisions, level start/end
    ├── game.py             # Game class: state machine (menu, game, pause, ...), clicks, config loading
    ├── levels.py           # Level creation from the A-Maze-ing package
    ├── player.py           # Player (Pac-Man)
    ├── ghosts.py           # Ghosts and their behavior
    ├── bfs.py              # Breadth-first search pathfinding
    ├── drawer.py           # Rendering with pygame-ce: screens, maze, entities, HUD, scores
    └── validation.py       # ConfigValidator: validation of the config file
```

> Check the one-line description of each file below and correct anything that doesn't match your code.

### Modules and relationships

| Module          | Responsibility                                                                                                                                                              |
|-----------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `__main__.py`   | Entry point. Creates `Game` and runs the pygame event loop: window close, mouse clicks, arrow keys, name typing. Calls `game.draw_state()` every frame (60 FPS). Saves the highscores when the window is closed. |
| `game.py`       | `Game` class. Application state machine, mouse-click handling on the buttons, config loading (`get_config`), level sequence, score hand-off, name entry for the highscore. Owns the `Engine`. |
| `engine.py`     | `Engine` class. Fixes the maze size (17 × 17) and cell size (65 px), creates the `Drawer`, starts each `Level`, moves the player and ghosts every frame, runs the collision checks, detects the end of a level, tracks pause time and draws the game elements. |
| `levels.py`     | `Level` class. Builds one level: ghost speed from the level number, maze from the `mazegenerator` package, pacgums and super-pacgums, the `Player` and the 4 ghosts. Handles pacgum / super-pacgum / ghost collisions, the 8 s frightened timer and the 110 s level timer. |
| `player.py`     | `Player` class. Smooth movement between cells, buffered direction, wall checks, respawn in the middle. `score` and `lives` are class attributes shared with `Game` and `Engine`. |
| `ghosts.py`     | `Ghost` base class (modes, path, movement, drawing) and `RedGhost`, `PinkGhost`, `BlueGhost`, `OrangeGhost`, each with its own corner and chase target.                       |
| `bfs.py`        | `pathfinding(grid, start, goal)`: shortest path through the maze corridors, used by the ghosts.                                                                             |
| `drawer.py`     | `Drawer` class. Loads the images from `graphics/`, draws the menus, maze, pacgums, HUD, highscores and the name-entry screen. Holds the highscore list.                       |
| `validation.py` | `ConfigValidator` (pydantic model for the config file) and the validator of the highscore list (name of 3 to 10 characters, non-negative integer score).                      |

> `bfs.py` and `drawer.py` are described from how the other files use them. Check their rows against the code.

### Relationships

```mermaid
flowchart TD
    M["__main__.py<br/>event loop"] --> G["game.py<br/>Game: state machine"]
    G --> V["validation.py<br/>ConfigValidator"]
    G --> E["engine.py<br/>Engine"]
    E --> D["drawer.py<br/>Drawer"]
    E --> L["levels.py<br/>Level"]
    L --> P["player.py<br/>Player"]
    L --> H["ghosts.py<br/>Ghosts"]
    H --> B["bfs.py"]
    L --> A[("maze_generator/")]
    D --> R[("graphics/")]
    G -. "score / lives" .-> P
    M -. "save on quit" .-> S[("pacman_scores.json")]
    G -. "save on Exit" .-> S
```

`__main__.py` creates a **`Game`** and feeds it the events (mouse clicks, keys). **`Game`** loads and validates the config (`validation.py`), decides which screen is active, and owns the **`Engine`**. For each level the **`Engine`** creates a **`Level`**, which generates the maze with the `mazegenerator` package, places the pacgums, and creates the **`Player`** and the 4 **ghosts**. Ghosts use **`bfs.py`** to find their way. The engine moves everything each frame and checks collisions and the end of the level, and signals to `Game` when a level is won or lost. The **`Drawer`** (owned by the engine) draws every screen using the images in `graphics/`. The highscores are written to `pacman_scores.json` when the player quits, either by closing the window (`__main__.py`) or with the *Exit* button (`game.py`).

---

## Project Management

We followed a structured approach and kept evidence of it in a dedicated directory:

**[`project_management/`](./project_management/)**

It contains (among others):

- Project timeline / Kanban and progress tracking versus plan
- Project analysis and the choices made
- Risk analysis and mitigation
- Team organization (who did what, how decisions were made, how issues were handled)
- Acceptance test plan (features tested, bugs found and fixed)
- Summary of blocking points or conflicts

**Team**: abouanan, ibouzekr

---

## Packaging and Deployment

- The game is packaged and published on a public platform (itch.io / Steam) as a **free, unlisted/private build**.
- The packaged game is fully functional and includes minimal in-package instructions (controls, options, configuration).
- The **packaging script/spec** is at the root of this repository, so the package can be regenerated during peer review.

> Add the link to your build and the exact packaging command.

---

## Resources

### References

- [The Pac-Man Dossier](https://pacman.holenet.info/): in-depth description of the original game's mechanics and ghost behavior
- [Pac-Man (Wikipedia)](https://en.wikipedia.org/wiki/Pac-Man): history and background
- [Python documentation](https://docs.python.org/3/)
- [pygame-ce documentation](https://pyga.me/docs/)
- [uv documentation](https://docs.astral.sh/uv/)
- [PEP 8](https://peps.python.org/pep-0008/) and [PEP 257](https://peps.python.org/pep-0257/): style and docstring conventions
- [flake8](https://flake8.pycqa.org/) and [mypy](https://mypy.readthedocs.io/): linting and static typing
- [itch.io documentation](https://itch.io/docs/): publishing and packaging
- Documentation of the assigned A-Maze-ing package

### Use of AI

AI tools were used as an assistant, not as a replacement for understanding. Every generated piece was reviewed, tested, and discussed with a peer before being kept.

> Fill this in honestly. Example structure:
> - **README drafting**: AI helped structure and draft this document from the subject; the content was then checked against the real code.
> - **Brainstorming**: ideas for ghost behavior and test cases.
> - **Boilerplate**: repetitive tasks (docstrings, type hints).
> - **Not delegated**: core game logic, the maze adapter, and the highscore system were designed and written by the team, who can explain them fully.