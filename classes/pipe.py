import pygame
import random
from classes.settings import PW, GAP, H, GH


class Pipe:
    MIN_H = 140
    # inflate(-40, -20) shrinks width by 40, height by 20:
    #   x offset = +20, y offset = +10
    _CW = PW - 40   # collision width  (constant)

    def __init__(self, x):
        self.x = float(x)

        usable      = H - GH
        max_gap_top = usable - GAP - self.MIN_H
        self.gap_y  = random.randint(self.MIN_H, max_gap_top)

        self.th = self.gap_y
        self.bh = usable - self.gap_y - GAP

        self.passed    = False
        self._top_surf = None
        self._bot_surf = None

        # Pre-computed collision rects — updated in-place every update() call.
        ix = int(x)
        self._top_rect = pygame.Rect(ix + 20, 10,                      self._CW, self.th - 20)
        self._bot_rect = pygame.Rect(ix + 20, self.th + GAP + 10, self._CW, self.bh - 20)

    def update(self, speed=2.0):
        self.x -= speed
        ix = int(self.x)
        self._top_rect.x = ix + 20
        self._bot_rect.x = ix + 20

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
