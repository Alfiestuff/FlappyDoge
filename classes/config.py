import json

CONFIG_FILE = "config.json"

RESOLUTIONS = [
    (800, 450), (1024, 576), (1200, 600), (1280, 720),
    (1366, 768), (1600, 900), (1920, 1080),
]

DEFAULTS = {
    "width": 1200,
    "height": 600,
    "fullscreen": False,
    "show_fps": False,
    "screen_shake": True,
}


def load_config():
    cfg = DEFAULTS.copy()
    try:
        with open(CONFIG_FILE) as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f)
    except Exception:
        pass
