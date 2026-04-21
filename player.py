import math

import pygame

from config import GRAVITY, JUMP_VELOCITY, PLAYER_SPEED, SLASH_FRAME_COUNT, SWORD_LENGTH
from sprites import create_quentin_sprite, draw_sword_slash


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 48, 62)
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.on_ground = False
        self.sprite = create_quentin_sprite()
        self.facing_right = True
        self.slash_frame = 0
        self._attack_key_prev = False

    def reset(self, x, y):
        self.rect.topleft = (x, y)
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.on_ground = False
        self.facing_right = True
        self.slash_frame = 0
        self._attack_key_prev = False

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        attack_now = keys[pygame.K_x]
        if attack_now and not self._attack_key_prev and self.slash_frame == 0:
            self.slash_frame = 1
        self._attack_key_prev = attack_now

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

        if self.slash_frame > 0:
            self.slash_frame += 1
            if self.slash_frame > SLASH_FRAME_COUNT:
                self.slash_frame = 0

    def draw(self, screen, camera_x):
        draw_rect = self.rect.move(-camera_x, 0)
        sprite = self.sprite
        if not self.facing_right:
            sprite = pygame.transform.flip(self.sprite, True, False)
        sw, sh = sprite.get_size()
        ox = draw_rect.centerx - sw // 2
        oy = draw_rect.bottom - sh
        screen.blit(sprite, (ox, oy))

        if self.slash_frame > 0:
            prog = (self.slash_frame - 1) / max(1, SLASH_FRAME_COUNT - 1)
            te = math.sin(prog * math.pi / 2)
            angle = math.radians(225 + 140 * te)
            shoulder_x = draw_rect.centerx + (16 if self.facing_right else -16)
            shoulder_y = draw_rect.bottom - sh + 38
            draw_sword_slash(screen, shoulder_x + 10, shoulder_y + 20, angle, self.facing_right)

    def get_sword_world_hit_rect(self) -> pygame.Rect | None:
        """Axis-aligned bounds of the blade this frame (world coords) for hit detection."""
        if self.slash_frame <= 0:
            return None
        sw, sh = self.sprite.get_size()
        shoulder_x = self.rect.centerx + (16 if self.facing_right else -16)
        shoulder_y = self.rect.bottom - sh + 38
        prog = (self.slash_frame - 1) / max(1, SLASH_FRAME_COUNT - 1)
        te = math.sin(prog * math.pi / 2)
        angle = math.radians(225 + 140 * te)
        if not self.facing_right:
            angle = math.pi - angle
        hx = shoulder_x + math.cos(angle) * SWORD_LENGTH
        hy = shoulder_y + math.sin(angle) * SWORD_LENGTH
        pad = 14.0
        minx = min(shoulder_x, hx) - pad
        maxx = max(shoulder_x, hx) + pad
        miny = min(shoulder_y, hy) - pad
        maxy = max(shoulder_y, hy) + pad
        return pygame.Rect(int(minx), int(miny), int(maxx - minx), int(maxy - miny))
