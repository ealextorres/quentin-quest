import pygame

from config import DEMON_H, DEMON_SPEED, DEMON_W, DEMON_WALK_FRAME_TICKS
from sprites import create_dead_demon_sprite, get_imp_walk_side_frames
from util import clamp

_IMP_WALK_CYCLE = 4


class Demon:
    """Patrols left/right on a single platform; 1 HP, dies to one sword hit."""

    def __init__(self, platform: pygame.Rect, x_offset: int):
        self.platform = platform
        self.hp = 1
        margin = 6
        self._patrol_left = platform.left + margin
        self._patrol_right = platform.right - DEMON_W - margin
        self.x = float(clamp(platform.left + x_offset, self._patrol_left, self._patrol_right))
        self.y = float(platform.top - DEMON_H)
        self.vx = DEMON_SPEED
        self._east_frames, self._west_frames = get_imp_walk_side_frames()
        self._walk_index = 0
        self._walk_tick = 0
        self.dead_sprite = create_dead_demon_sprite()

    @property
    def alive_sprite(self) -> pygame.Surface:
        frames = self._east_frames if self.vx > 0 else self._west_frames
        return frames[self._walk_index]

    @property
    def rect(self) -> pygame.Rect:
        if self.hp > 0:
            return pygame.Rect(int(self.x), int(self.y), DEMON_W, DEMON_H)
        dw, dh = self.dead_sprite.get_size()
        return pygame.Rect(int(self.x), int(self.y), dw, dh)

    def hurt_rect(self) -> pygame.Rect:
        if self.hp <= 0:
            return pygame.Rect(0, 0, 0, 0)
        return pygame.Rect(int(self.x) + 4, int(self.y) + 4, DEMON_W - 8, DEMON_H - 8)

    def update(self) -> None:
        if self.hp <= 0:
            return
        self._walk_tick += 1
        if self._walk_tick >= DEMON_WALK_FRAME_TICKS:
            self._walk_tick = 0
            self._walk_index = (self._walk_index + 1) % _IMP_WALK_CYCLE
        self.x += self.vx
        if self.x <= self._patrol_left:
            self.x = self._patrol_left
            self.vx = DEMON_SPEED
        elif self.x >= self._patrol_right:
            self.x = self._patrol_right
            self.vx = -DEMON_SPEED

    def take_damage(self, amount: int) -> None:
        if self.hp <= 0:
            return
        self.hp -= amount
        if self.hp <= 0:
            dw, dh = self.dead_sprite.get_size()
            self.y = float(self.platform.top - dh)
            self.x = self.x + (DEMON_W - dw) / 2
