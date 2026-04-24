import math
import os

import pygame

from config import DEMON_H, DEMON_W, SWORD_LENGTH

_ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")
# imp_walk.png: 4×4 grid — row 0 north, row 1 east (right), row 2 south, row 3 west (left); 4 frames per row.
_IMP_GRID = 4
_IMP_ROW_EAST = 1
_IMP_ROW_WEST = 3
_imp_walk_side_frames: tuple[tuple[pygame.Surface, ...], tuple[pygame.Surface, ...]] | None = None

_QUENTIN_SHEET_COLS = 14
_QUENTIN_SHEET_ROWS = 4
_QUENTIN_ROW_RIGHT = 1
_QUENTIN_ROW_LEFT = 3
_QUENTIN_IDLE_COLS = (0, 1)
_QUENTIN_WALK_COLS = (2, 3, 4, 5, 6, 7, 8, 9)
_QUENTIN_ATTACK_COLS = (10, 11, 12, 13)
_quentin_animation_sets: dict[str, tuple[pygame.Surface, ...]] | None = None


def get_imp_walk_side_frames() -> tuple[tuple[pygame.Surface, ...], tuple[pygame.Surface, ...]]:
    """Return (east_frames, west_frames), each 4 surfaces scaled to demon size; shared by all demons."""
    global _imp_walk_side_frames
    if _imp_walk_side_frames is not None:
        return _imp_walk_side_frames
    path = os.path.join(_ASSET_DIR, "imp_walk.png")
    sheet = pygame.image.load(path).convert_alpha()
    sw, sh = sheet.get_size()
    cw = sw // _IMP_GRID
    ch = sh // _IMP_GRID
    east: list[pygame.Surface] = []
    west: list[pygame.Surface] = []
    for col in range(_IMP_GRID):
        for row, bucket in ((_IMP_ROW_EAST, east), (_IMP_ROW_WEST, west)):
            rect = pygame.Rect(col * cw, row * ch, cw, ch)
            scaled = pygame.transform.scale(sheet.subsurface(rect), (DEMON_W, DEMON_H))
            bucket.append(scaled)
    _imp_walk_side_frames = (tuple(east), tuple(west))
    return _imp_walk_side_frames


def get_quentin_animation_sets() -> dict[str, tuple[pygame.Surface, ...]]:
    """Return Quentin animation strips from assets/quentin_animations.png."""
    global _quentin_animation_sets
    if _quentin_animation_sets is not None:
        return _quentin_animation_sets

    path = os.path.join(_ASSET_DIR, "quentin_animations.png")
    sheet = pygame.image.load(path).convert_alpha()
    sw, sh = sheet.get_size()
    cw = sw // _QUENTIN_SHEET_COLS
    ch = sh // _QUENTIN_SHEET_ROWS

    def strip(row: int, cols: tuple[int, ...]) -> tuple[pygame.Surface, ...]:
        frames: list[pygame.Surface] = []
        for col in cols:
            rect = pygame.Rect(col * cw, row * ch, cw, ch)
            frame = sheet.subsurface(rect).copy()
            frames.append(frame)
        return tuple(frames)

    _quentin_animation_sets = {
        "idle_right": strip(_QUENTIN_ROW_RIGHT, _QUENTIN_IDLE_COLS),
        "walk_right": strip(_QUENTIN_ROW_RIGHT, _QUENTIN_WALK_COLS),
        "attack_right": strip(_QUENTIN_ROW_RIGHT, _QUENTIN_ATTACK_COLS),
        "idle_left": strip(_QUENTIN_ROW_LEFT, _QUENTIN_IDLE_COLS),
        "walk_left": strip(_QUENTIN_ROW_LEFT, _QUENTIN_WALK_COLS),
        "attack_left": strip(_QUENTIN_ROW_LEFT, _QUENTIN_ATTACK_COLS),
    }
    return _quentin_animation_sets


def create_quentin_sprite():
    """Quentin — armored French bulldog knight. High-detail vector art (pygame.draw)."""
    w, h = 76, 100
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2

    pygame.draw.polygon(
        s,
        (52, 68, 128),
        [(10, 52), (8, 88), (68, 88), (66, 52), (52, 46), (24, 46)],
    )
    pygame.draw.lines(s, (186, 158, 72), False, [(12, 80), (38, 84), (64, 80)], 2)
    pygame.draw.ellipse(s, (142, 44, 52), (4, 36, 22, 20))
    pygame.draw.ellipse(s, (142, 44, 52), (50, 36, 22, 20))

    pygame.draw.ellipse(s, (148, 154, 162), (2, 30, 26, 22))
    pygame.draw.ellipse(s, (148, 154, 162), (48, 30, 26, 22))
    pygame.draw.arc(s, (100, 106, 118), (2, 30, 26, 22), 2.8, 5.5, 2)
    pygame.draw.arc(s, (100, 106, 118), (48, 30, 26, 22), 3.8, 6.5, 2)

    pygame.draw.ellipse(s, (138, 142, 152), (14, 40, 48, 38))
    pygame.draw.ellipse(s, (108, 112, 122), (14, 40, 48, 38), 2)
    pygame.draw.line(s, (198, 202, 212), (cx, 44), (cx, 72), 3)
    pygame.draw.line(s, (168, 172, 182), (cx - 1, 44), (cx - 1, 72), 1)
    pygame.draw.circle(s, (196, 168, 88), (cx, 58), 7)
    pygame.draw.circle(s, (228, 212, 140), (cx, 58), 4)
    pygame.draw.circle(s, (150, 130, 72), (cx, 58), 7, 1)

    for i in range(-2, 3):
        pygame.draw.circle(s, (200, 168, 90), (cx + i * 7, 42), 3)
        pygame.draw.circle(s, (236, 220, 150), (cx + i * 7 - 1, 41), 1)

    pygame.draw.ellipse(s, (214, 178, 148), (22, 8, 32, 30))
    pygame.draw.ellipse(s, (188, 150, 128), (22, 8, 32, 30), 1)
    pygame.draw.ellipse(s, (42, 38, 44), (24, 18, 12, 10))
    pygame.draw.ellipse(s, (42, 38, 44), (40, 18, 12, 10))
    pygame.draw.ellipse(s, (52, 46, 50), (30, 22, 16, 12))
    pygame.draw.ellipse(s, (196, 160, 140), (28, 26, 20, 14))
    pygame.draw.polygon(s, (34, 30, 32), [(36, 34), (38, 38), (34, 38)])

    pygame.draw.polygon(s, (72, 64, 68), [(24, 16), (18, 0), (28, 10)])
    pygame.draw.polygon(s, (72, 64, 68), [(52, 16), (58, 0), (48, 10)])
    pygame.draw.polygon(s, (200, 150, 158), [(24, 14), (22, 6), (26, 10)])
    pygame.draw.polygon(s, (200, 150, 158), [(52, 14), (54, 6), (50, 10)])

    pygame.draw.ellipse(s, (252, 250, 248), (26, 16, 10, 8))
    pygame.draw.ellipse(s, (252, 250, 248), (40, 16, 10, 8))
    pygame.draw.circle(s, (28, 26, 32), (31, 20), 4)
    pygame.draw.circle(s, (28, 26, 32), (45, 20), 4)
    pygame.draw.circle(s, (255, 255, 255), (32, 18), 2)
    pygame.draw.circle(s, (255, 255, 255), (46, 18), 2)

    pygame.draw.ellipse(s, (158, 162, 172), (16, 78, 18, 16))
    pygame.draw.ellipse(s, (158, 162, 172), (42, 78, 18, 16))
    pygame.draw.ellipse(s, (128, 132, 142), (18, 82, 14, 10))
    pygame.draw.ellipse(s, (128, 132, 142), (44, 82, 14, 10))

    return s


def create_kubie_sprite():
    """Forest witch Kubie — same vector style as the player (pygame.draw primitives)."""
    sprite = pygame.Surface((60, 90), pygame.SRCALPHA)
    pygame.draw.polygon(
        sprite,
        (42, 98, 90),
        [(2, 54), (6, 30), (18, 24), (30, 22), (42, 24), (54, 30), (58, 54), (52, 78), (8, 78)],
    )
    pygame.draw.polygon(sprite, (88, 52, 108), [(14, 52), (22, 36), (38, 36), (46, 52)])
    pygame.draw.ellipse(sprite, (34, 34, 40), (13, 46, 34, 30))
    pygame.draw.ellipse(sprite, (28, 28, 34), (15, 48, 30, 26), 2)
    pygame.draw.ellipse(sprite, (228, 228, 238), (24, 56, 14, 12))
    pygame.draw.circle(sprite, (186, 158, 72), (30, 50), 5)
    pygame.draw.circle(sprite, (210, 190, 110), (30, 50), 3)
    pygame.draw.ellipse(sprite, (48, 46, 52), (17, 24, 26, 24))
    pygame.draw.ellipse(sprite, (72, 68, 74), (22, 34, 16, 14))
    pygame.draw.polygon(sprite, (38, 36, 42), [(18, 28), (14, 10), (22, 22)])
    pygame.draw.polygon(sprite, (38, 36, 42), [(42, 28), (46, 10), (38, 22)])
    pygame.draw.ellipse(sprite, (52, 48, 62), (9, 18, 42, 11))
    pygame.draw.ellipse(sprite, (36, 32, 44), (9, 18, 42, 11), 1)
    pygame.draw.polygon(sprite, (44, 40, 54), [(19, 22), (30, 2), (41, 22)])
    pygame.draw.polygon(sprite, (32, 28, 38), [(19, 22), (30, 2), (41, 22)], 1)
    pygame.draw.rect(sprite, (58, 118, 98), (22, 20, 16, 4), border_radius=2)
    pygame.draw.circle(sprite, (255, 228, 130), (30, 4), 4)
    pygame.draw.circle(sprite, (44, 40, 54), (32, 3), 4)
    pygame.draw.circle(sprite, (22, 20, 22), (23, 32), 3)
    pygame.draw.circle(sprite, (22, 20, 22), (37, 32), 3)
    pygame.draw.circle(sprite, (250, 250, 252), (24, 31), 1)
    pygame.draw.circle(sprite, (250, 250, 252), (38, 31), 1)
    pygame.draw.polygon(sprite, (28, 26, 30), [(28, 40), (32, 44), (24, 44)])
    pygame.draw.ellipse(sprite, (52, 50, 54), (15, 74, 13, 14))
    pygame.draw.ellipse(sprite, (52, 50, 54), (32, 74, 13, 14))
    return sprite


def create_skull_sprite():
    skull = pygame.Surface((28, 28), pygame.SRCALPHA)
    pygame.draw.ellipse(skull, (224, 214, 195), (3, 3, 22, 20))
    pygame.draw.rect(skull, (218, 208, 188), (7, 16, 14, 8))
    pygame.draw.circle(skull, (42, 37, 35), (10, 12), 3)
    pygame.draw.circle(skull, (42, 37, 35), (18, 12), 3)
    pygame.draw.polygon(skull, (42, 37, 35), [(14, 14), (12, 18), (16, 18)])
    return skull


def create_dead_demon_sprite():
    """Defeated demon — flat smoky puff on the ground."""
    s = pygame.Surface((48, 26), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (52, 48, 58), (2, 8, 44, 16))
    pygame.draw.ellipse(s, (88, 32, 42), (8, 4, 18, 12))
    pygame.draw.ellipse(s, (88, 32, 42), (24, 6, 14, 10))
    pygame.draw.circle(s, (120, 120, 130), (14, 14), 3)
    pygame.draw.circle(s, (120, 120, 130), (32, 16), 2)
    pygame.draw.line(s, (40, 36, 48), (10, 18), (38, 20), 2)
    return s


def draw_sword_slash(screen, pivot_x, pivot_y, angle, facing_right):
    """Simple arming sword for an overhead slash (pivot at shoulder)."""
    if not facing_right:
        angle = math.pi - angle
    dx = math.cos(angle)
    dy = math.sin(angle)
    hx = pivot_x + dx * SWORD_LENGTH
    hy = pivot_y + dy * SWORD_LENGTH
    pygame.draw.line(screen, (228, 232, 240), (pivot_x, pivot_y), (int(hx), int(hy)), 5)
    pygame.draw.line(screen, (150, 158, 172), (pivot_x, pivot_y), (int(hx), int(hy)), 2)
    gx = -dy * 10
    gy = dx * 10
    pygame.draw.line(
        screen,
        (186, 152, 78),
        (int(pivot_x - gx), int(pivot_y - gy)),
        (int(pivot_x + gx), int(pivot_y + gy)),
        4,
    )
    pygame.draw.circle(screen, (210, 175, 90), (int(pivot_x), int(pivot_y)), 6)
    pygame.draw.circle(screen, (120, 95, 48), (int(pivot_x), int(pivot_y)), 6, 1)
