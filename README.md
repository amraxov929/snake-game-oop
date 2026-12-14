# Snake Game – OOP Project

A classic Snake game written in Python with a `tkinter` GUI, built as a term project for an **Object-Oriented Programming** course. The game is structured around the four core OOP principles and the **State pattern**, and ships with a custom installer that enforces a *single-installation* policy on Windows.

## Features

- Smooth grid-based gameplay on a 28 × 24 board with border walls
- Three food types:
  - **Food** – red circle, +1 point, snake grows
  - **Bonus food** – blinking yellow square, +5 points
  - **Poison food** – purple triangle, −3 points
- Level system: the game speeds up as you eat more food
- Persistent high score (`highscore.json`)
- Menu, playing, paused and game-over screens
- Python installer / uninstaller and an NSIS script for a Windows setup package
- PyInstaller build script for a standalone `.exe`

## Requirements

- Python 3.8+
- `tkinter` (bundled with Python on Windows/macOS; on Linux: `sudo apt install python3-tk`)
- Optional: [PyInstaller](https://pyinstaller.org) to build an `.exe` (`pip install pyinstaller`)
- Optional: [NSIS 3.x](https://nsis.sourceforge.io) to build the Windows setup package

## Run the game

```bash
python game.py
```

## Controls

| Key | Action |
|---|---|
| ↑ / W | Move up |
| ↓ / S | Move down |
| ← / A | Move left |
| → / D | Move right |
| P | Pause / resume |
| Enter / Space | Start game |
| Enter / Space / R | Restart (on game-over screen) |
| Esc | Back to main menu (on game-over screen) |

## OOP design

The game consists of 13 classes.

| Principle | Where it is applied |
|---|---|
| **Abstraction** | `GameObject` and `GameState` are abstract base classes (`abc.ABC`) |
| **Encapsulation** | Private members such as `__segments`, `__direction`, `__score`, exposed through properties and methods |
| **Inheritance** | `GameObject → Snake, Food, Wall`; `Food → BonusFood, PoisonFood`; `GameState → MenuState, PlayingState, PausedState, GameOverState` |
| **Polymorphism** | `draw()`, `update()` and `render()` behave differently in each subclass; the engine calls them without knowing the concrete type |

Other classes: `ScoreManager` (score and high score persistence), `LevelManager` (level and speed), and `SnakeGame` (the main engine that drives the current state).

```
GameObject (ABC)            GameState (ABC)
├── Snake                   ├── MenuState
├── Wall                    ├── PlayingState
└── Food                    ├── PausedState
    ├── BonusFood           └── GameOverState
    └── PoisonFood
```

## Installer and single-installation mechanism

`install.py` installs the game and registers it on the system. The installer can run **only once per machine**, using a two-layer check:

1. A lock file at `%PROGRAMDATA%\SnakeGame\install.lock` (or `~/.config/SnakeGame/install.lock` on Linux)
2. A registry entry under `HKLM\SOFTWARE\OOPProject\SnakeGame` (Windows only)

`uninstall.py` removes the game and the registry entry but deliberately keeps the lock file, so the same package cannot be installed again.

```bash
python install.py     # install (run as administrator on Windows)
python uninstall.py   # uninstall
```

`installer.nsi` implements the same logic as a native Windows setup package (`makensis installer.nsi` → `SnakeGame_Setup_v1.0.0.exe`).

## Building an executable

`build.py` packages the game into a single `snake_game.exe` with PyInstaller:

```bash
pip install pyinstaller
python build.py
```

> **Note:** `build.py` and `installer.nsi` expect the layout `src/game.py`, `installer/` and `dist/`, while the files in this repository are kept in one folder. Move `game.py` into `src/` before building, or adjust the paths at the top of the scripts.

## Project files

| File | Description |
|---|---|
| `game.py` | Game source code |
| `install.py` | Python installer with single-installation check |
| `uninstall.py` | Python uninstaller |
| `installer.nsi` | NSIS script for the Windows setup package |
| `build.py` | PyInstaller build script |
| `Teknik_Dokumantasyon.docx` | Technical documentation (Turkish) |
| `README.txt` | Original project notes (Turkish) |

## Note

The in-game text and the technical documentation are in Turkish.
