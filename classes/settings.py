from classes.config import load_config

_cfg = load_config()

W, H = _cfg["width"], _cfg["height"]
FULLSCREEN   = _cfg["fullscreen"]
SHOW_FPS     = _cfg["show_fps"]
SCREEN_SHAKE = _cfg["screen_shake"]

FPS = 60
GRAV = 0.25
FLAP = -4
MAX_FALL = 10

# ── scale gameplay geometry to the chosen resolution (tuned at 1200x600) ──
_BASE_W, _BASE_H = 1200, 600
_SCALE = min(W / _BASE_W, H / _BASE_H)
SCALE = _SCALE

GAP     = max(90,  int(130 * _SCALE))
PW      = max(60,  int(100 * _SCALE))
SPACING = max(280, int(450 * _SCALE))
SPEED   = 2.0 * _SCALE

GROUND  = int(50 * _SCALE)
GW, GH  = int(80 * _SCALE), int(50 * _SCALE)

BIRD_W, BIRD_H = int(76 * _SCALE), int(40 * _SCALE)
MIN_H = max(80, int(140 * _SCALE))

MAX_SPEED       = 5.5 * _SCALE
SPEED_PER_POINT = 0.06 * _SCALE
