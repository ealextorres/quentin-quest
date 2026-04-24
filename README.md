# Quentinquistador (Python + Pygame)

A side-scrolling platformer starring **Quentin**, an armored French bulldog knight. Clear **three levels** in order: **Burning City**, **Moonlit Forest**, and **Cave**.

## Goal

- **Finish each level** by walking **past the right edge** of the world (`world_width` in `levels.py`).
- **Skulls** are optional pickups (HUD counter only).
- **Demons** patrol some platforms; one sword hit defeats them. Touching a live demon **costs 1 HP**; at **0 HP** you die.

## Setup

1. Create and activate a virtual environment (recommended). Windows PowerShell:
  - `python -m venv .venv`
  - `.\.venv\Scripts\Activate.ps1`
2. Install dependencies:
  - `pip install -r requirements.txt`
  - This project uses **pygame-ce** (works with current Python versions).
3. Run:
  - `python main.py`

## Controls

- **Move:** `A` / `D` or Left / Right arrows  
- **Jump:** `Space`, `W`, or Up arrow  
- **Attack (sword):** `X`  
- **Continue** (title / level clear / game over): `Enter`  
- **Quit:** `Esc` or close the window

## Art assets (`assets/`)


| File                     | Use                                                               |
| ------------------------ | ----------------------------------------------------------------- |
| `quentin_animations.png` | Quentin idle / walk / attack (14×4 sheet; transparent background) |
| `imp_walk.png`           | Demon walk (4×4 sheet; east/west rows used for patrol)            |
| `city_background.png`    | City level full-scroll background                                 |
| `forest_background.png`  | Forest and cave levels full-scroll background                     |


## Project layout


| Module           | Role                                                                                     |
| ---------------- | ---------------------------------------------------------------------------------------- |
| `main.py`        | Entry point                                                                              |
| `game.py`        | Main loop, levels, HUD, camera, combat hooks                                             |
| `player.py`      | Quentin movement, slash timing, HP, animation state                                      |
| `enemies.py`     | Demons                                                                                   |
| `levels.py`      | `LevelSpec`: platforms, skulls, demon spawns, `world_width`                              |
| `sprites.py`     | Sprite-sheet loaders (Quentin, imp), vector skull / Kubie / dead demon, sword VFX helper |
| `backgrounds.py` | PNG backgrounds + procedural art for the title screen                                    |
| `config.py`      | Screen size, physics, sword, demon, HP tuning                                            |
| `util.py`        | `clamp`                                                                                  |


Tweak movement, sword reach, HP, and demon speed in `**config.py`**. Add or resize platforms in `**levels.py**` (see comments there for `world_width` and demon spawn indices).

## TODO

- Add another level in `levels.py` and append it to `Game.LEVEL_SPECS` in `game.py`.
- Re-enable **Kubie** on the forest finale (sprite helper is in `sprites.py`; wire-up lives in `game.py` `_load_level`).
- Add sound effects where hits, jumps, or level clears occur.
- Replace procedural title art with a static image, or add parallax mid-layers back over the PNG backgrounds.

