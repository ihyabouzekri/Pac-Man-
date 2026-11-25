# Pac-Man Project Management 

A Pac-Man game built in Python with `pygame-ce`, featuring a maze, ghosts with pathfinding, power-ups, a menu, and a persistent high-score board.

> **Project period:** November 1 – November 23, 2026
> **Team:** Ihya Bouzekri ([@ihyabouzekri](https://github.com/ihyabouzekri)) and Ayoub Bouanani ([@AyouBouanani](https://github.com/AyouBouanani))

---

## Table of Contents

- [Features](#features)
- [Team & Responsibilities](#team--responsibilities)
- [How We Worked](#how-we-worked)
- [Project Timeline](#project-timeline)
- [Code Quality](#code-quality)

---

## Features

- Maze rendering and a level system with progression
- Smooth Pac-Man movement with an animated mouth
- Ghosts that chase the player using BFS pathfinding
- Gums and super gums: eating a super gum makes the ghosts flee
- Collision handling between the player and ghosts
- Main menu with start game, instructions, high scores and exit
- Win and lose screens
- Saved high-score board

---

## Team & Responsibilities

We split the project along a natural line: **Ihya focused on the player and the game feel**, while **Ayoub focused on the ghost AI and the menus/scores system**. We both helped with bug fixing and polish at the end.

### Ihya Bouzekri: Gameplay, Player & Visuals

| Area | What was done |
|------|---------------|
| Project structure | Organized and later restructured the folders |
| Maze | Maze display, fixed maze size |
| Player | Pac-Man movement, smooth movement, mouth animation |
| Collectibles | Drawing gums, eating gums, super gum behavior |
| Ghost interaction | Ghosts flee after a super gum, player/ghost collisions |
| graphics | Game graphics, per-mode graphics, ghost smooth movement |
| Game flow | Level progress, final working version, cleanup |
| Testing | Testing and fixing bugs and logic issues |
| UI polish | Fixed the score display on the win and lose screens |

### Ayoub Bouanani: Ghost AI, Menus & Scores

| Area | What was done |
|------|---------------|
| Setup | Maze printing and the first `pygame-ce` test |
| Core logic | Initial player and level classes |
| Ghost AI | Ghosts, BFS pathfinding, target path updates |
| Menus | Main menu, start game, exit, instructions |
| Scores | Scoreboard, high scores, saving scores |
| End screens | Win and lose pages |
| Bug fixes | Fixed score handling when there are more than 10 scores |
| Code quality | Fixed `mypy` and `flake8` issues, wrote the README |

---

## How We Worked

- **Parallel work on separate areas.** Because the player/visuals and the ghost AI/menus lived in different parts of the code, we could work at the same time without constantly overwriting each other.
- **Frequent, small commits.** We committed regularly, usually a feature or a fix at a time, which made it easy to track progress and go back when something broke.
- **Hand-offs between features.** Features built by one of us were extended by the other. For example, Ayoub's ghost pathfinding was integrated with Ihya's collisions and super-gum behavior, and Ayoub's menu and scoreboard were connected to the game flow Ihya built.
- **Test and fix cycles.** After each major feature we ran the game, found bugs and logic issues, and fixed them before moving on.
- **Final cleanup together.** In the last days we cleaned up the code, fixed the remaining UI and score bugs, and made the project pass `mypy` and `flake8`.

---

## Project Timeline

### Week 1 (Nov 1 – Nov 8): Foundation

| Date | Who | Milestone |
|------|-----|-----------|
| Nov 1 | Ayoub | Printed the maze and tested `pygame-ce` |
| Nov 6 | Ihya | Restructured the project folders |
| Nov 8 | Ihya | Maze display done, fixed maze size, added Pac-Man movement |
| Nov 8 | Ayoub | Added player + level, implemented BFS |

### Week 2 (Nov 9 – Nov 15): Ghosts & Movement

| Date | Who | Milestone |
|------|-----|-----------|
| Nov 9 | Ayoub | First ghosts implemented and tweaked |
| Nov 10 | Ayoub | More ghost edits |
| Nov 10 | Ihya | Improved movement |
| Nov 11 | Ihya | Added smooth movement for Pac-Man (needed fixing) |
| Nov 12 – 13 | Ihya | Several rounds of player movement updates; player now moves correctly |
| Nov 15 | Ihya | Design edits, smooth ghost movement, player mouth animation |
| Nov 15 | Ayoub | Updated the ghosts' target path |

### Week 3 (Nov 16 – Nov 19): Gameplay Features & Menu

| Date | Who | Milestone |
|------|-----|-----------|
| Nov 16 | Ihya | Drew the gums |
| Nov 17 | Ihya | Player can eat gums; ghosts flee after a super gum; player/ghost collisions |
| Nov 18 | Ihya | Per-mode graphics, level progress, ghost collisions |
| Nov 18 | Ayoub | Menu, scoreboard, start game and exit (pause still missing) |
| Nov 19 | Ihya | Updated the game graphics |
| Nov 19 | Ayoub | Updated the menu, added instructions and high scores |

### Week 4 (Nov 20 – Nov 23): Testing, Polish & Release

| Date | Who | Milestone |
|------|-----|-----------|
| Nov 20 | Ihya | Testing, bug and logic fixes |
| Nov 20 | Ayoub | Added win and lose pages and score saving |
| Nov 22 | Ihya | Final structure updates |
| Nov 23 | Ihya | "Last working Pac-Man", cleaned version with bugs fixed, fixed score on win/lose UI |
| Nov 23 | Ayoub | Fixed `mypy` and `flake8`, wrote the README, fixed scores with more than 10 entries |

---

