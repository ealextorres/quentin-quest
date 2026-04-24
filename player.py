import math

import pygame

from config import (
    GRAVITY,
    JUMP_VELOCITY,
    PLAYER_HIT_INVULN_FRAMES,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    SLASH_FRAME_COUNT,
    SWORD_LENGTH,
)
from sprites import get_quentin_animation_sets

# Sword-hit pivot offset from sprite shoulder anchor.
SWORD_PIVOT_X = 10
SWORD_PIVOT_Y = 20
IDLE_FRAME_TICKS = 16
WALK_FRAME_TICKS = 5


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 48, 62)
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.on_ground = False
        self.animations = get_quentin_animation_sets()
        self.current_sprite = self.animations["idle_right"][0]
        self.facing_right = True
        self.slash_frame = 0
        self._attack_key_prev = False
        self._idle_anim_tick = 0
        self._idle_anim_index = 0
        self._walk_anim_tick = 0
        self._walk_anim_index = 0
        self.hp = PLAYER_MAX_HP
        self.damage_invuln_frames = 0

    def reset(self, x, y):
        self.rect.topleft = (x, y)
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.on_ground = False
        self.facing_right = True
        self.slash_frame = 0
        self._attack_key_prev = False
        self._idle_anim_tick = 0
        self._idle_anim_index = 0
        self._walk_anim_tick = 0
        self._walk_anim_index = 0
        self.current_sprite = self.animations["idle_right"][0]
        self.hp = PLAYER_MAX_HP
        self.damage_invuln_frames = 0

    def take_damage(self, amount: int) -> None:
        if self.damage_invuln_frames > 0 or self.hp <= 0:
            return
        self.hp -= amount
        self.damage_invuln_frames = PLAYER_HIT_INVULN_FRAMES

    def update(self, platforms):
        if self.damage_invuln_frames > 0:
            self.damage_invuln_frames -= 1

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

        right = self.facing_right
        if self.slash_frame > 0:
            attack_key = "attack_right" if right else "attack_left"
            attack_frames = self.animations[attack_key]
            t = (self.slash_frame - 1) / max(1, SLASH_FRAME_COUNT - 1)
            idx = min(len(attack_frames) - 1, int(t * len(attack_frames)))
            self.current_sprite = attack_frames[idx]
        elif abs(self.velocity_x) > 0.1 and self.on_ground:
            walk_key = "walk_right" if right else "walk_left"
            walk_frames = self.animations[walk_key]
            self._walk_anim_tick += 1
            if self._walk_anim_tick >= WALK_FRAME_TICKS:
                self._walk_anim_tick = 0
                self._walk_anim_index = (self._walk_anim_index + 1) % len(walk_frames)
            self.current_sprite = walk_frames[self._walk_anim_index]
        else:
            idle_key = "idle_right" if right else "idle_left"
            idle_frames = self.animations[idle_key]
            self._idle_anim_tick += 1
            if self._idle_anim_tick >= IDLE_FRAME_TICKS:
                self._idle_anim_tick = 0
                self._idle_anim_index = (self._idle_anim_index + 1) % len(idle_frames)
            self.current_sprite = idle_frames[self._idle_anim_index]

    def draw(self, screen, camera_x):
        draw_rect = self.rect.move(-camera_x, 0)
        sprite = self.current_sprite
        if self.damage_invuln_frames > 0 and (self.damage_invuln_frames // 4) % 2 == 0:
            hurt = sprite.copy()
            hurt.fill((255, 130, 130), special_flags=pygame.BLEND_RGB_MULT)
            sprite = hurt

        sw, sh = sprite.get_size()
        ox = draw_rect.centerx - sw // 2
        oy = draw_rect.bottom - sh
        screen.blit(sprite, (ox, oy))

    def get_sword_world_hit_rect(self) -> pygame.Rect | None:
        """Axis-aligned bounds of the blade this frame (world coords) for hit detection."""
        if self.slash_frame <= 0:
            return None
        sw, sh = self.current_sprite.get_size()
        shoulder_x = self.rect.centerx + (16 if self.facing_right else -16)
        shoulder_y = self.rect.bottom - sh + 38
        pivot_x = shoulder_x + SWORD_PIVOT_X
        pivot_y = shoulder_y + SWORD_PIVOT_Y
        prog = (self.slash_frame - 1) / max(1, SLASH_FRAME_COUNT - 1)
        te = math.sin(prog * math.pi / 2)
        angle = math.radians(225 + 140 * te)
        if not self.facing_right:
            angle = math.pi - angle
        hx = pivot_x + math.cos(angle) * SWORD_LENGTH
        hy = pivot_y + math.sin(angle) * SWORD_LENGTH
        pad = 14.0
        minx = min(pivot_x, hx) - pad
        maxx = max(pivot_x, hx) + pad
        miny = min(pivot_y, hy) - pad
        maxy = max(pivot_y, hy) + pad
        return pygame.Rect(int(minx), int(miny), int(maxx - minx), int(maxy - miny))
