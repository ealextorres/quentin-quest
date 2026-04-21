import math
import random
import sys

import pygame

from backgrounds import (
    create_burning_sky,
    create_city_layer,
    create_forest_tree_layer,
    create_moonlit_sky,
)
from config import FPS, SCREEN_HEIGHT, SCREEN_WIDTH, SWORD_DAMAGE
from enemies import Demon
from levels import (
    LevelSpec,
    build_city_level,
    build_forest_level,
    spec_to_platforms,
    spec_to_skulls,
)
from player import Player
from sprites import create_kubie_sprite, create_skull_sprite
from util import clamp


class Game:
    LEVEL_SPECS: tuple[LevelSpec, ...] = (build_city_level(), build_forest_level())

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Quentin Quest")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 24)
        self.big_font = pygame.font.SysFont("consolas", 30, bold=True)
        self.small_font = pygame.font.SysFont("consolas", 20)
        self.title_font = pygame.font.SysFont("consolas", 48, bold=True)

        self.player = Player(0, 0)
        self.skull_sprite = create_skull_sprite()

        self.level_index = 0
        self.spec: LevelSpec | None = None
        self.world_width = SCREEN_WIDTH
        self.camera_x = 0
        self.platforms: list[pygame.Rect] = []
        self.skulls: list[pygame.Rect] = []
        self.collected = 0
        self.total_skulls = 0

        self.sky: pygame.Surface | None = None
        self.city_far: pygame.Surface | None = None
        self.city_mid: pygame.Surface | None = None
        self.forest_far: pygame.Surface | None = None
        self.forest_mid: pygame.Surface | None = None
        self.flame_points: list[int] = []

        self.kubie_sprite: pygame.Surface | None = None
        self.kubie_world_rect: pygame.Rect | None = None

        self.awaiting_continue = False
        self.game_complete = False
        self.player_dead = False

        self.on_title_screen = True
        self.title_sky = create_burning_sky(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.title_city = create_city_layer(SCREEN_WIDTH, 270)
        self.title_flame_x = [random.randint(0, SCREEN_WIDTH) for _ in range(14)]

        self.enemies: list[Demon] = []
        self._enemies_slash_hits: set[Demon] = set()

    def _draw_title_screen(self) -> None:
        self.screen.blit(self.title_sky, (0, 0))
        self.screen.blit(self.title_city, (0, 240))
        ticks = pygame.time.get_ticks()
        for i, x in enumerate(self.title_flame_x):
            pulse = (ticks * 0.005) + i
            h = 10 + int(math.sin(pulse) * 5)
            y = SCREEN_HEIGHT - 28 - (i % 3) * 2
            pygame.draw.polygon(
                self.screen,
                (255, 70 + i * 5 % 100, 28),
                [(x, y), (x + 9, y - h), (x + 18, y)],
            )

        title = self.title_font.render("Quentin Quest", True, (255, 238, 200))
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 140))
        sub = self.font.render("A skull-collecting platform adventure", True, (220, 200, 185))
        self.screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 208))

        blink = 0.5 + 0.5 * math.sin(ticks * 0.006)
        prompt_color = (int(200 + 55 * blink), int(210 + 45 * blink), int(190 + 50 * blink))
        prompt = self.big_font.render("Press Enter to start", True, prompt_color)
        self.screen.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, 320))
        esc = self.small_font.render("Esc to quit", True, (160, 150, 145))
        self.screen.blit(esc, (SCREEN_WIDTH // 2 - esc.get_width() // 2, 368))

    def _load_level(self, index: int) -> None:
        self.level_index = index
        self.spec = self.LEVEL_SPECS[index]
        spec = self.spec
        self.world_width = spec.world_width
        self.platforms = spec_to_platforms(spec)
        self.skulls = spec_to_skulls(spec)
        self.collected = 0
        self.total_skulls = len(self.skulls)
        self.awaiting_continue = False
        self.game_complete = False
        self.player_dead = False

        sx, sy = spec.spawn
        self.player.reset(sx, sy)
        self.camera_x = int(clamp(sx - SCREEN_WIDTH // 2, 0, self.world_width - SCREEN_WIDTH))

        self.enemies = []
        self._enemies_slash_hits = set()
        for pi, xoff in spec.demon_spawns:
            if 0 <= pi < len(self.platforms):
                self.enemies.append(Demon(self.platforms[pi], xoff))

        if spec.background == "city":
            self.sky = create_burning_sky(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.city_far = create_city_layer(self.world_width, 270)
            self.city_mid = create_city_layer(self.world_width, 330)
            self.forest_far = None
            self.forest_mid = None
            self.flame_points = [random.randint(0, SCREEN_WIDTH) for _ in range(18)]
            self.kubie_sprite = None
            self.kubie_world_rect = None
        else:
            self.sky = create_moonlit_sky(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.forest_far = create_forest_tree_layer(self.world_width, 320, seed=19, parallax_factor=0.35)
            self.forest_mid = create_forest_tree_layer(self.world_width, 380, seed=23, parallax_factor=0.7)
            self.city_far = None
            self.city_mid = None
            self.flame_points = []
            self.kubie_sprite = create_kubie_sprite()
            plat_x, plat_y, plat_w, _ = spec.platforms[-1]
            sw, sh = self.kubie_sprite.get_size()
            kx = plat_x + plat_w // 2 - sw // 2
            ky = plat_y - sh
            self.kubie_world_rect = pygame.Rect(kx, ky, sw, sh)

        pygame.display.set_caption(f"Quentin Quest — {spec.title}")

    def _try_advance_level(self) -> None:
        self._load_level(self.level_index + 1)

    def _return_to_title_screen(self) -> None:
        self.player_dead = False
        self.on_title_screen = True
        self.awaiting_continue = False
        self.game_complete = False
        self.spec = None
        self.platforms = []
        self.skulls = []
        self.enemies = []
        self._enemies_slash_hits = set()
        self.kubie_sprite = None
        self.kubie_world_rect = None
        pygame.display.set_caption("Quentin Quest")

    def _draw_background(self):
        assert self.spec is not None and self.sky is not None
        self.screen.blit(self.sky, (0, 0))

        if self.spec.background == "city":
            assert self.city_far is not None and self.city_mid is not None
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
        else:
            assert self.forest_far is not None and self.forest_mid is not None
            self.screen.blit(self.forest_far, (-int(self.camera_x * 0.22), 200))
            self.screen.blit(self.forest_mid, (-int(self.camera_x * 0.48), 250))
            ticks = pygame.time.get_ticks()
            mist_alpha = 55 + int(math.sin(ticks * 0.0018) * 12)
            mist = pygame.Surface((SCREEN_WIDTH, 120), pygame.SRCALPHA)
            mist.fill((40, 55, 62, mist_alpha))
            self.screen.blit(mist, (0, SCREEN_HEIGHT - 120))

    def _draw_platforms(self):
        assert self.spec is not None
        if self.spec.background == "city":
            outer = (86, 55, 49)
            inner = (140, 88, 70)
        else:
            outer = (32, 44, 38)
            inner = (52, 68, 56)

        for rect in self.platforms:
            draw_rect = rect.move(-self.camera_x, 0)
            pygame.draw.rect(self.screen, outer, draw_rect, border_radius=5)
            pygame.draw.rect(self.screen, inner, draw_rect.inflate(-8, -8), border_radius=4)

    def _draw_skulls(self):
        bob = math.sin(pygame.time.get_ticks() * 0.01) * 2.5
        for skull in self.skulls:
            draw_rect = skull.move(-self.camera_x, 0)
            self.screen.blit(self.skull_sprite, (draw_rect.x, draw_rect.y + bob))

    def _draw_enemies(self) -> None:
        for enemy in self.enemies:
            dr = enemy.rect.move(-self.camera_x, 0)
            if enemy.hp > 0:
                self.screen.blit(enemy.alive_sprite, dr.topleft)
            else:
                self.screen.blit(enemy.dead_sprite, dr.topleft)

    def _update_enemies(self) -> None:
        if self.awaiting_continue or self.player_dead:
            return
        for enemy in self.enemies:
            enemy.update()

    def _apply_sword_hits(self) -> None:
        if self.awaiting_continue or self.player_dead:
            return
        if self.player.slash_frame == 0:
            self._enemies_slash_hits.clear()
            return
        blade = self.player.get_sword_world_hit_rect()
        if blade is None:
            return
        for enemy in self.enemies:
            if enemy.hp <= 0 or enemy in self._enemies_slash_hits:
                continue
            if blade.colliderect(enemy.hurt_rect()):
                enemy.take_damage(SWORD_DAMAGE)
                self._enemies_slash_hits.add(enemy)

    def _draw_kubie(self) -> None:
        if self.kubie_sprite is None or self.kubie_world_rect is None:
            return
        if self.spec is None or self.spec.background != "forest":
            return
        r = self.kubie_world_rect.move(-self.camera_x, 0)
        self.screen.blit(self.kubie_sprite, r.topleft)
        bob = math.sin(pygame.time.get_ticks() * 0.007) * 3
        label = self.small_font.render("Kubie — forest witch", True, (215, 200, 240))
        ly = max(6, r.y - 22 + bob)
        self.screen.blit(label, (r.centerx - label.get_width() // 2, ly))

    def _collect_skulls(self):
        if self.awaiting_continue or self.player_dead:
            return
        remaining = []
        for skull in self.skulls:
            if self.player.rect.colliderect(skull):
                self.collected += 1
            else:
                remaining.append(skull)
        self.skulls = remaining

    def _check_level_finish(self) -> None:
        if self.awaiting_continue or self.player_dead:
            return
        if self.player.rect.right >= self.world_width:
            self.awaiting_continue = True
            if self.level_index + 1 >= len(self.LEVEL_SPECS):
                self.game_complete = True

    def _update_camera(self):
        target = self.player.rect.centerx - SCREEN_WIDTH // 2
        self.camera_x = int(clamp(target, 0, max(0, self.world_width - SCREEN_WIDTH)))

    def _draw_hud(self):
        assert self.spec is not None
        level_line = f"Level {self.level_index + 1}/{len(self.LEVEL_SPECS)} — {self.spec.title}"
        self.screen.blit(self.font.render(level_line, True, (230, 220, 210)), (18, 12))
        self.screen.blit(
            self.font.render(f"Skulls: {self.collected}/{self.total_skulls}", True, (248, 225, 206)),
            (18, 40),
        )
        tip = self.small_font.render(
            "Move: A/D or Arrows   Jump: Space/W/Up   Attack: X   Esc: quit",
            True,
            (200, 190, 185),
        )
        self.screen.blit(tip, (18, 68))

        if (
            self.spec.background == "forest"
            and self.kubie_world_rect
            and not self.player_dead
            and not self.awaiting_continue
        ):
            if self.player.rect.colliderect(self.kubie_world_rect.inflate(110, 40)):
                greet = self.small_font.render(
                    'Kubie: "Moon-touched wanderer… you found the clearing."',
                    True,
                    (175, 200, 185),
                )
                self.screen.blit(greet, (SCREEN_WIDTH // 2 - greet.get_width() // 2, SCREEN_HEIGHT - 86))

        if self.player_dead:
            banner = self.big_font.render("You fell into the abyss.", True, (255, 120, 110))
            self.screen.blit(banner, (SCREEN_WIDTH // 2 - banner.get_width() // 2, 96))
            hint = self.small_font.render("Press Enter to return to the title screen", True, (220, 210, 190))
            self.screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, 134))
        elif self.awaiting_continue:
            if self.game_complete:
                msg = "You conquered the city and the moonlit forest. Press Enter to play again."
            else:
                msg = "The flames die down… Press Enter to enter the forest."
            banner = self.big_font.render(msg, True, (255, 232, 138))
            self.screen.blit(banner, (SCREEN_WIDTH // 2 - banner.get_width() // 2, 96))
            hint = self.small_font.render("Enter: continue", True, (220, 210, 190))
            self.screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, 134))

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if self.on_title_screen:
                            self.on_title_screen = False
                            self._load_level(0)
                        elif self.player_dead:
                            self._return_to_title_screen()
                        elif self.awaiting_continue:
                            if self.game_complete:
                                self._load_level(0)
                            else:
                                self._try_advance_level()

            if self.on_title_screen:
                self._draw_title_screen()
                pygame.display.flip()
                continue

            if not self.awaiting_continue and not self.player_dead:
                self._apply_sword_hits()
                self.player.update(self.platforms)
                self._update_enemies()
                if self.player.rect.top > SCREEN_HEIGHT:
                    self.player_dead = True
            self._collect_skulls()
            if not self.awaiting_continue and not self.player_dead:
                self._check_level_finish()
            if not self.player_dead:
                self._update_camera()

            self._draw_background()
            self._draw_platforms()
            self._draw_skulls()
            self._draw_enemies()
            self._draw_kubie()
            self.player.draw(self.screen, self.camera_x)
            self._draw_hud()
            pygame.display.flip()

        pygame.quit()
        sys.exit()
