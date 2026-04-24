"""Screen size, physics, and combat tuning."""

SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 620
FPS = 60

GRAVITY = 0.85
PLAYER_SPEED = 5.2
JUMP_VELOCITY = -16.5

SLASH_FRAME_COUNT = 16
# Blade reach (pixels); must be long enough to overlap demon hurt boxes at melee range.
SWORD_LENGTH = 82
# Damage dealt to an enemy per successful slash hit (one hit per enemy per slash).
SWORD_DAMAGE = 1

DEMON_W = 40
DEMON_H = 48
DEMON_SPEED = 2.5
# Game ticks per walk animation step (60 FPS).
DEMON_WALK_FRAME_TICKS = 6
DEMON_CONTACT_DAMAGE = 1

PLAYER_MAX_HP = 3
# Frames of invulnerability after Quentin is hit (at 60 FPS ~0.83s).
PLAYER_HIT_INVULN_FRAMES = 50
