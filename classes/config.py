import json
import re
import glob
import subprocess

CONFIG_FILE = "config.json"

# ── Resolution list (sorted smallest → largest by pixel count) ───────────────
# Native resolution is appended at runtime if it isn't already present.
_PRESET_RESOLUTIONS = [
    (800, 450), (1024, 576), (1200, 600), (1280, 720),
    (1366, 768), (1600, 900), (1920, 1080),
]


# ── Display detection ─────────────────────────────────────────────────────────

def _parse_xrandr(text):
    """Return (w, h) of the largest currently active connected display."""
    best = (0, 0)
    for line in text.splitlines():
        if " connected" in line:
            # e.g. "HDMI-A-1 connected 2560x1440+0+0 ..."
            m = re.search(r"(\d+)x(\d+)\+\d+\+\d+", line)
            if m:
                w, h = int(m.group(1)), int(m.group(2))
                if w * h > best[0] * best[1]:
                    best = (w, h)
    return best if best[0] else None


def _detect_native():
    """
    Detect the largest connected monitor's resolution without pygame.
    Tries in order: xrandr → wlr-randr → /sys/class/drm → None.
    Returns (width, height) or None on failure.
    """
    # X11 / XWayland
    try:
        out = subprocess.run(
            ["xrandr", "--query"],
            capture_output=True, text=True, timeout=3
        ).stdout
        result = _parse_xrandr(out)
        if result:
            return result
    except Exception:
        pass

    # Wayland (wlroots: sway, river, Hyprland, etc.)
    try:
        out = subprocess.run(
            ["wlr-randr"],
            capture_output=True, text=True, timeout=3
        ).stdout
        # "  2560x1440 px, 59.95 Hz"
        m = re.search(r"(\d+)x(\d+)\s+px", out)
        if m:
            return int(m.group(1)), int(m.group(2))
    except Exception:
        pass

    # Wayland (KDE / KScreen)
    try:
        out = subprocess.run(
            ["kscreen-doctor", "--json"],
            capture_output=True, text=True, timeout=3
        ).stdout
        data = json.loads(out)
        best = (0, 0)
        for output in data.get("outputs", []):
            mode = output.get("currentModeId", "")
            for m_data in output.get("modes", []):
                if str(m_data.get("id")) == str(mode):
                    s = m_data.get("size", {})
                    w, h = s.get("width", 0), s.get("height", 0)
                    if w * h > best[0] * best[1]:
                        best = (w, h)
        if best[0]:
            return best
    except Exception:
        pass

    # DRM sysfs — works without a compositor running
    try:
        best = (0, 0)
        for path in glob.glob("/sys/class/drm/*/modes"):
            with open(path) as f:
                first = f.readline().strip()
            if "x" in first:
                parts = first.split("x", 1)
                w = int(parts[0])
                h = int(re.match(r"\d+", parts[1]).group())
                if w * h > best[0] * best[1]:
                    best = (w, h)
        if best[0]:
            return best
    except Exception:
        pass

    return None


def _best_windowed(native):
    """
    Return the largest resolution from RESOLUTIONS that fits inside 90% of
    the native display. Falls back to 1200×600 if detection failed or nothing fits.
    """
    if native:
        cap_w, cap_h = int(native[0] * 0.90), int(native[1] * 0.90)
        best = None
        for w, h in RESOLUTIONS:  # already sorted ascending
            if w <= cap_w and h <= cap_h:
                best = (w, h)
        if best:
            return best
    return (1200, 600)


# ── Build the resolution list (inserts native if not already present) ─────────

NATIVE = _detect_native()  # (w, h) or None — exported for the Options UI

if NATIVE and NATIVE not in _PRESET_RESOLUTIONS:
    RESOLUTIONS = sorted(_PRESET_RESOLUTIONS + [NATIVE], key=lambda r: r[0] * r[1])
else:
    RESOLUTIONS = list(_PRESET_RESOLUTIONS)


# ── Defaults (computed once, used when config.json is missing or incomplete) ──

DEFAULTS = {
    "width":        _best_windowed(NATIVE)[0],
    "height":       _best_windowed(NATIVE)[1],
    "fullscreen":   False,
    "show_fps":     False,
    "screen_shake": True,
}


# ── Public API ────────────────────────────────────────────────────────────────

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
            json.dump(cfg, f, indent=2)
    except Exception:
        pass
