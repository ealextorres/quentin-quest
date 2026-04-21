import math
import random
import sys

import pygame


SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 620
FPS = 60

GRAVITY = 0.85
PLAYER_SPEED = 5.2
JUMP_VELOCITY = -16.5

TOTAL_SKULLS = 14


def clamp(value, low, high):
    return max(low, min(high, value))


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
            # Broken roof silhouette.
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


def create_player_sprite():
    sprite = pygame.Surface((56, 72), pygame.SRCALPHA)
    # Armor chest and torso.
    pygame.draw.ellipse(sprite, (118, 124, 136), (8, 30, 40, 30))
    pygame.draw.ellipse(sprite, (86, 90, 100), (10, 32, 36, 26), 2)
    pygame.draw.rect(sprite, (146, 54, 58), (11, 24, 34, 10), border_radius=5)
    # Head.
    pygame.draw.ellipse(sprite, (194, 160, 132), (13, 5, 30, 26))
    pygame.draw.ellipse(sprite, (96, 82, 72), (13, 17, 30, 12))
    # Ears.
    pygame.draw.polygon(sprite, (76, 64, 60), [(14, 10), (9, 0), (18, 6)])
    pygame.draw.polygon(sprite, (76, 64, 60), [(42, 10), (47, 0), (38, 6)])
    # Eyes.
    pygame.draw.circle(sprite, (24, 24, 24), (22, 17), 2)
    pygame.draw.circle(sprite, (24, 24, 24), (34, 17), 2)
    # Front paws.
    pygame.draw.ellipse(sprite, (205, 174, 146), (14, 56, 10, 12))
    pygame.draw.ellipse(sprite, (205, 174, 146), (32, 56, 10, 12))
    # Shoulder armor.
    pygame.draw.ellipse(sprite, (142, 148, 158), (2, 28, 14, 12))
    pygame.draw.ellipse(sprite, (142, 148, 158), (40, 28, 14, 12))
    return sprite


def create_skull_sprite():
    skull = pygame.Surface((28, 28), pygame.SRCALPHA)
    pygame.draw.ellipse(skull, (224, 214, 195), (3, 3, 22, 20))
    pygame.draw.rect(skull, (218, 208, 188), (7, 16, 14, 8))
    pygame.draw.circle(skull, (42, 37, 35), (10, 12), 3)
    pygame.draw.circle(skull, (42, 37, 35), (18, 12), 3)
    pygame.draw.polygon(skull, (42, 37, 35), [(14, 14), (12, 18), (16, 18)])
    return skull


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 48, 62)
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.on_ground = False
        self.sprite = create_player_sprite()
        self.facing_right = True

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        move_axis = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_axis -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_axis += 1

        self.velocity_x = move_axis * PLAYER_SPEED
        if move_axis != 0:
            self.facing_right = move_axis > 0

        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.velocity_y = JUMP_VELOCITY
            self.on_ground = False

        self.velocity_y += GRAVITY
        self.velocity_y = min(self.velocity_y, 18)

        self.rect.x += int(self.velocity_x)
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity_x > 0:
                    self.rect.right = platform.left
                elif self.velocity_x < 0:
                    self.rect.left = platform.right

        self.rect.y += int(self.velocity_y)
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.velocity_y > 0:
                    self.rect.bottom = platform.top
                    self.velocity_y = 0
                    self.on_ground = True
                elif self.velocity_y < 0:
                    self.rect.top = platform.bottom
                    self.velocity_y = 0

    def draw(self, screen, camera_x):
        draw_rect = self.rect.move(-camera_x, 0)
        sprite = self.sprite
        if not self.facing_right:
            sprite = pygame.transform.flip(self.sprite, True, False)
        screen.blit(sprite, (draw_rect.x - 4, draw_rect.y - 8))


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Quentinquistador: Burning City Run")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 24)
        self.big_font = pygame.font.SysFont("consolas", 34, bold=True)

        self.world_width = 2900
        self.camera_x = 0
        self.player = Player(80, 300)
        self.platforms = self._build_level()
        self.skulls = self._build_skulls()
        self.collected = 0
        self.finished = False

        self.sky = create_burning_sky(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.city_far = create_city_layer(self.world_width, 270)
        self.city_mid = create_city_layer(self.world_width, 330)
        self.skull_sprite = create_skull_sprite()

        self.flame_points = [random.randint(0, SCREEN_WIDTH) for _ in range(18)]

    def _build_level(self):
        return [
            pygame.Rect(0, 540, 420, 80),
            pygame.Rect(480, 495, 250, 28),
            pygame.Rect(790, 445, 190, 24),
            pygame.Rect(1070, 400, 240, 24),
            pygame.Rect(1380, 452, 170, 24),
            pygame.Rect(1610, 505, 300, 26),
            pygame.Rect(1970, 458, 220, 24),
            pygame.Rect(2270, 408, 220, 24),
            pygame.Rect(2520, 360, 230, 24),
            pygame.Rect(2735, 520, 165, 100),
        ]

    def _build_skulls(self):
        points = [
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
        ]
        return [pygame.Rect(x, y, 28, 28) for x, y in points]

    def _draw_background(self):
        self.screen.blit(self.sky, (0, 0))
        self.screen.blit(self.city_far, (-int(self.camera_x * 0.28), 240))
        self.screen.blit(self.city_mid, (-int(self.camera_x * 0.56), 290))

        for i, x in enumerate(self.flame_points):
            pulse = (pygame.time.get_ticks() * 0.005) + i
            h = 12 + int(math.sin(pulse) * 6)
            y = SCREEN_HEIGHT - 25 - (i % 4) * 2
            pygame.draw.polygon(
                self.screen,
                (255, 80 + i * 3 % 120, 30),
                [(x, y), (x + 10, y - h), (x + 20, y)],
            )

    def _draw_platforms(self):
        for rect in self.platforms:
            draw_rect = rect.move(-self.camera_x, 0)
            pygame.draw.rect(self.screen, (86, 55, 49), draw_rect, border_radius=5)
            pygame.draw.rect(self.screen, (140, 88, 70), draw_rect.inflate(-8, -8), border_radius=4)

    def _draw_skulls(self):
        bob = math.sin(pygame.time.get_ticks() * 0.01) * 2.5
        for skull in self.skulls:
            draw_rect = skull.move(-self.camera_x, 0)
            self.screen.blit(self.skull_sprite, (draw_rect.x, draw_rect.y + bob))

    def _collect_skulls(self):
        remaining = []
        for skull in self.skulls:
            if self.player.rect.colliderect(skull):
                self.collected += 1
            else:
                remaining.append(skull)
        self.skulls = remaining
        if self.collected >= TOTAL_SKULLS:
            self.finished = True

    def _update_camera(self):
        target = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_x = int(clamp(target, 0, self.world_width - SCREEN_WIDTH))

    def _draw_hud(self):
        text = self.font.render(f"Skulls: {self.collected}/{TOTAL_SKULLS}", True, (248, 225, 206))
        self.screen.blit(text, (18, 16))
        tip = self.font.render("Move: A/D or Arrows   Jump: Space/W/Up", True, (248, 225, 206))
        self.screen.blit(tip, (18, 44))
        if self.finished:
            banner = self.big_font.render("All skulls collected! The city is yours.", True, (255, 232, 138))
            self.screen.blit(banner, (SCREEN_WIDTH // 2 - banner.get_width() // 2, 88))

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS)
            _ = dt
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            self.player.update(self.platforms)
            self._collect_skulls()
            self._update_camera()

            self._draw_background()
            self._draw_platforms()
            self._draw_skulls()
            self.player.draw(self.screen, self.camera_x)
            self._draw_hud()
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
