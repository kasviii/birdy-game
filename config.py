"""Central config: sizes, colors, gesture mappings, timings."""

# --- Model ---
MODEL_PATH = "hand_landmarker.task"

# --- Windows ---
GAME_W, GAME_H = 900, 500
CAM_W, CAM_H = 480, 360

# --- Ground / physics ---
GROUND_Y = 380
GRAVITY = 2200.0          # px/s^2
JUMP_VELOCITY = -820.0
DOUBLE_JUMP_VELOCITY = -680.0
BASE_SCROLL_SPEED = 260.0   # px/s
MAX_SCROLL_SPEED = 720.0
SPEEDUP_PER_SEC = 2.2       # scroll speed increases this much every second

# --- Duck ---
DUCK_X = 130
DUCK_W, DUCK_H = 46, 50
DUCK_CROUCH_H = 28

# --- Gesture -> action mapping ---
GESTURE_ACTIONS = {
    "index_up": "jump",
    "peace": "double_jump",
    "fist": "duck",
    "shaka": "sprint",
    "open_palm": "slow_motion",
    "devil_horns": "shield",
    "ok_sign": "coin_magnet",
    "thumbs_up": "night_toggle",
}

GESTURE_LABELS = {
    "index_up": "Jump",
    "peace": "Double Jump",
    "fist": "Duck",
    "shaka": "Sprint Boost",
    "open_palm": "Slow Motion",
    "devil_horns": "Shield",
    "ok_sign": "Coin Magnet",
    "thumbs_up": "Night Mode",
    "none": "-",
}

# --- Power-up cooldowns (seconds) ---
COOLDOWNS = {
    "sprint": 6.0,
    "slow_motion": 8.0,
    "shield": 12.0,
    "coin_magnet": 10.0,
    "night_toggle": 2.0,
}

# --- Power-up active durations (seconds) ---
POWERUP_DURATIONS = {
    "sprint": 2.5,
    "slow_motion": 3.0,
    "shield": 4.0,
    "coin_magnet": 5.0,
}

# --- Colors ---
DAY = {
    "sky_top": (135, 206, 235),
    "sky_bottom": (200, 235, 245),
    "ground": (222, 184, 135),
    "ground_line": (139, 101, 60),
    "duck_body": (255, 221, 51),
    "duck_beak": (255, 140, 0),
    "text": (30, 30, 30),
    "hud_bg": (255, 255, 255),
}

NIGHT = {
    "sky_top": (10, 12, 40),
    "sky_bottom": (35, 30, 70),
    "ground": (60, 55, 75),
    "ground_line": (30, 25, 45),
    "duck_body": (255, 221, 51),
    "duck_beak": (255, 140, 0),
    "text": (230, 230, 230),
    "hud_bg": (20, 20, 30),
}

WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
RED = (220, 60, 60)
GREEN = (60, 200, 100)
GOLD = (255, 200, 40)
BLUE = (60, 140, 230)
GREY = (120, 120, 120)
BROWN = (110, 80, 50)