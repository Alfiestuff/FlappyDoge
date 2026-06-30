import os
import sys
import pygame
from .settings import W, H, GW, GH

HS_FILE = "highscore.txt"


def restart_app():
    """Re-exec the current process so a fresh resolution/display mode applies cleanly."""
    pygame.quit()
    python = sys.executable
    os.execv(python, [python] + sys.argv)


def load_hs():
    try:
        with open(HS_FILE) as f:
            return max(0, int(f.read().strip()))
    except Exception:
        return 0


def save_hs(score):
    try:
        with open(HS_FILE, "w") as f:
            f.write(str(score))
    except Exception:
        pass


def make_grass_strip(grass_img):
    strip = pygame.Surface((W + GW, GH), pygame.SRCALPHA)
    for i in range(W // GW + 2):
        strip.blit(grass_img, (i * GW, 0))
    return strip


def draw_grass(surf, grass_strip, offset):
    surf.blit(grass_strip, (-(int(offset) % GW), H - GH))


def make_shadowed(font, text, color, shadow_color=(0, 0, 0), offset=2):
    """Pre-composite a text surface with its drop shadow into one SRCALPHA surface."""
    t,  _ = font.render(text, color)
    sh, _ = font.render(text, shadow_color)
    w, h = t.get_size()
    out = pygame.Surface((w + offset, h + offset), pygame.SRCALPHA)
    out.blit(sh, (offset, offset))
    out.blit(t,  (0, 0))
    return out
