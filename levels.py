from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class LevelSpec:
    """Static definition for one level (geometry + presentation)."""

    key: str
    title: str
    background: str  # "city" | "forest"
    world_width: int
    spawn: tuple[int, int]
    platforms: tuple[tuple[int, int, int, int], ...]
    skull_points: tuple[tuple[int, int], ...]
    # (platform_index, x_offset_from_platform_left) for patrolling demons.
    demon_spawns: tuple[tuple[int, int], ...] = ()

def build_cave_level() -> LevelSpec:
    return LevelSpec(
        key="cave",
        title="Cave",
        background="cave",
        world_width=3200,
        spawn=(80, 300),
        platforms=(
            (0, 540, 3200, 80),
        ),
        skull_points=(
            (130, 490),
            (320, 490),
            (545, 450),
            (670, 450),
            (840, 400),
            (930, 400),
        ),
    )

def build_city_level() -> LevelSpec:
    return LevelSpec(
        key="city",
        title="Burning City",
        background="city",
        world_width=3200,
        spawn=(80, 300),
        platforms=(
            (0, 540, 420, 80),
            (480, 495, 250, 28),
            (790, 445, 190, 24),
            (1070, 400, 240, 24),
            (1380, 452, 170, 24),
            (1610, 505, 300, 26),
            (1970, 458, 220, 24),
            (2270, 408, 220, 24),
            (2520, 360, 230, 24),
            (2735, 520, 465, 100),
        ),
        skull_points=(
            (130, 490),
            (320, 490),
            (545, 450),
            (670, 450),
            (840, 400),
            (930, 400),
            (1130, 355),
            (1260, 355),
            (1450, 407),
            (1690, 460),
            (1840, 460),
            (2025, 413),
            (2340, 363),
            (2590, 315),
        ),
        demon_spawns=((2, 75), (5, 40), (8, 100)),
    )


def build_forest_level() -> LevelSpec:
    return LevelSpec(
        key="forest",
        title="Moonlit Forest",
        background="forest",
        world_width=3300,
        spawn=(70, 320),
        platforms=(
            (0, 540, 380, 80),
            (420, 502, 200, 22),
            (660, 458, 170, 20),
            (880, 418, 210, 20),
            (1140, 378, 160, 20),
            (1340, 335, 220, 20),
            (1620, 388, 150, 20),
            (1820, 432, 260, 22),
            (2130, 388, 180, 20),
            (2360, 348, 200, 20),
            (2600, 398, 190, 20),
            (2830, 448, 200, 22),
            (2920, 520, 380, 100),
        ),
        skull_points=(
            (100, 512),
            (280, 512),
            (470, 474),
            (560, 474),
            (720, 430),
            (950, 390),
            (1220, 350),
            (1485, 307),
            (1700, 360),
            (1950, 404),
            (2250, 360),
            (2460, 320),
            (2700, 370),
            (2920, 420),
            (3040, 492),
        ),
        demon_spawns=((2, 75), (5, 40), (8, 100)),
    )


def spec_to_platforms(spec: LevelSpec) -> list[pygame.Rect]:
    return [pygame.Rect(*t) for t in spec.platforms]


def spec_to_skulls(spec: LevelSpec) -> list[pygame.Rect]:
    return [pygame.Rect(x, y, 28, 28) for x, y in spec.skull_points]
