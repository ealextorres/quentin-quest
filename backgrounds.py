import os
import random

import pygame

_ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")

def load_city_background(world_width: int, screen_height: int) -> pygame.Surface:
    """Load ``assets/city_background.png``, scaled to the level size (pixels; scrolls with camera)."""
    path = os.path.join(_ASSET_DIR, "city_background.png")
    raw = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(raw, (world_width, screen_height))

def load_forest_background(world_width: int, screen_height: int) -> pygame.Surface:
    """Load ``assets/forest_background.png``, scaled to the level size (pixels; scrolls with camera)."""
    path = os.path.join(_ASSET_DIR, "forest_background.png")
    raw = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(raw, (world_width, screen_height))

def create_burning_sky(width, height):
    surface = pygame.Surface((width, height))
    top_color = (48, 30, 38)
    bottom_color = (206, 123, 88)
    for y in range(height):
        t = y / max(1, height - 1)
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))
    return surface


def create_city_layer(width, height):
    layer = pygame.Surface((width, height), pygame.SRCALPHA)
    rng = random.Random(7)

    for _ in range(35):
        building_w = rng.randint(45, 120)
        building_h = rng.randint(90, 280)
        x = rng.randint(0, width - building_w)
        y = height - building_h
        shade = rng.randint(26, 58)
        pygame.draw.rect(layer, (shade, shade // 2, shade // 2, 220), (x, y, building_w, building_h))
        if rng.random() < 0.35:
            pygame.draw.polygon(
                layer,
                (shade + 8, shade // 2 + 5, shade // 2 + 5, 220),
                [(x, y), (x + building_w // 2, y - rng.randint(8, 24)), (x + building_w, y)],
            )
        for _ in range(rng.randint(1, 3)):
            fx = rng.randint(x + 2, x + building_w - 14)
            fy = rng.randint(y + 6, y + building_h - 14)
            pygame.draw.rect(layer, (255, rng.randint(75, 130), 40, 230), (fx, fy, rng.randint(10, 18), 7))

    return layer


def create_moonlit_sky(width, height):
    surface = pygame.Surface((width, height))
    top_color = (22, 18, 48)
    mid_color = (35, 32, 72)
    bottom_color = (10, 14, 22)
    mid_y = int(height * 0.42)
    for y in range(height):
        if y <= mid_y:
            t = y / max(1, mid_y)
            r = int(top_color[0] + (mid_color[0] - top_color[0]) * t)
            g = int(top_color[1] + (mid_color[1] - top_color[1]) * t)
            b = int(top_color[2] + (mid_color[2] - top_color[2]) * t)
        else:
            t = (y - mid_y) / max(1, height - mid_y - 1)
            r = int(mid_color[0] + (bottom_color[0] - mid_color[0]) * t)
            g = int(mid_color[1] + (bottom_color[1] - mid_color[1]) * t)
            b = int(mid_color[2] + (bottom_color[2] - mid_color[2]) * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))

    rng = random.Random(11)
    for _ in range(140):
        sx = rng.randint(0, width - 1)
        sy = rng.randint(0, height // 2 + 30)
        dim = rng.randint(150, 255)
        pygame.draw.circle(surface, (dim, dim, min(255, dim + 12)), (sx, sy), rng.choice((0, 0, 1)))

    mx, my = width - 95, 72
    pygame.draw.circle(surface, (255, 252, 220), (mx, my), 40)
    pygame.draw.circle(surface, (30, 35, 55), (mx - 14, my - 10), 36)
    pygame.draw.circle(surface, (245, 240, 210), (mx, my), 34)
    pygame.draw.circle(surface, (210, 205, 175), (mx - 6, my - 4), 6)

    return surface


def create_forest_tree_layer(width, height, seed, parallax_factor):
    layer = pygame.Surface((width, height), pygame.SRCALPHA)
    rng = random.Random(seed)
    count = max(28, width // int(38 + 20 * parallax_factor))
    for _ in range(count):
        cx = rng.randint(20, width - 20)
        trunk_w = rng.randint(12, 26 + int(14 * (1 - parallax_factor)))
        trunk_h = rng.randint(int(height * 0.35), height)
        canopy_w = rng.randint(50, 110 + int(40 * (1 - parallax_factor)))
        canopy_h = rng.randint(36, 70)
        y_ground = height
        trunk_top = y_ground - trunk_h
        shade = rng.randint(4, 18 + int(8 * parallax_factor))
        green = rng.randint(6, 18)
        color_canopy = (shade, shade + green, shade + 4, 238)
        color_trunk = (shade + 2, shade + 6, shade + 1, 250)
        pygame.draw.ellipse(
            layer,
            color_canopy,
            (cx - canopy_w // 2, trunk_top - canopy_h + 8, canopy_w, canopy_h),
        )
        if rng.random() < 0.45:
            arm = rng.randint(18, 40)
            pygame.draw.polygon(
                layer,
                color_trunk,
                [
                    (cx, trunk_top + 10),
                    (cx + arm, trunk_top - rng.randint(4, 18)),
                    (cx + 4, trunk_top + 16),
                ],
            )
        pygame.draw.rect(
            layer,
            color_trunk,
            (cx - trunk_w // 2, trunk_top, trunk_w, trunk_h),
            border_radius=3,
        )
    return layer
