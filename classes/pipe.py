import pygame
import random
from classes.settings import PW, GAP, H, GH, MIN_H, SCALE

# Collision box is shrunk in from the visible pipe edges — was a fixed
# -40/-20 inflate at base resolution (1200x600); now scaled with it.
_X_OFF = max(8, int(20 * SCALE))   # half of the total width shrink
_Y_OFF = max(4, int(10 * SCALE))   # half of the total height shrink
_CW    = max(20, PW - 2 * _X_OFF)  # collision width (constant per pipe)


class Pipe:
    def __init__(self, x):
        self.x = float(x)

        usable      = H - GH
        max_gap_top = usable - GAP - MIN_H
        self.gap_y  = random.randint(MIN_H, max_gap_top)

        self.th = self.gap_y
        self.bh = usable - self.gap_y - GAP

        self.passed    = False
        self._top_surf = None
        self._bot_surf = None

        # Pre-computed collision rects — updated in-place every update() call.
        ix = int(x)
        self._top_rect = pygame.Rect(ix + _X_OFF, _Y_OFF,                      _CW, self.th - 2 * _Y_OFF)
        self._bot_rect = pygame.Rect(ix + _X_OFF, self.th + GAP + _Y_OFF, _CW, self.bh - 2 * _Y_OFF)

    def update(self, speed=2.0):
        self.x -= speed
        ix = int(self.x)
        self._top_rect.x = ix + _X_OFF
        self._bot_rect.x = ix + _X_OFF

    def draw(self, surf, pipe_img, show_hitbox=False):
        if self._top_surf is None:
            self._top_surf = pygame.transform.flip(
                pygame.transform.scale(pipe_img, (PW, self.th)),
                False, True
            )
            self._bot_surf = pygame.transform.scale(pipe_img, (PW, self.bh))

        ix = int(self.x)
        surf.blit(self._top_surf, (ix, 0))
        surf.blit(self._bot_surf, (ix, self.th + GAP))

        if show_hitbox:
            pygame.draw.rect(surf, (255, 0, 0), self._top_rect, 2)
            pygame.draw.rect(surf, (255, 0, 0), self._bot_rect, 2)

    def rects(self):
        return self._top_rect, self._bot_rect
