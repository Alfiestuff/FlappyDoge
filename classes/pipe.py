import pygame
import random
from classes.settings import PW, GAP, H, GH

class Pipe:
    MIN_H = 140

    def __init__(self, x):
        self.x = x

        usable = H - GH
        max_gap_top = usable - GAP - self.MIN_H
        self.gap_y = random.randint(self.MIN_H, max_gap_top)

        self.th = self.gap_y
        self.bh = usable - self.gap_y - GAP

        self.passed = False
        self._top_surf = None
        self._bot_surf = None

    def update(self):
        self.x -= 2

    def draw(self, surf, pipe_img, show_hitbox=False):
        if self._top_surf is None:
            self._top_surf = pygame.transform.flip(
                pygame.transform.scale(pipe_img, (PW, self.th)),
                False, True
            )
            self._bot_surf = pygame.transform.scale(pipe_img, (PW, self.bh))

        surf.blit(self._top_surf, (self.x, 0))
        surf.blit(self._bot_surf, (self.x, self.th + GAP))

        if show_hitbox:
            for r in self.rects():
                pygame.draw.rect(surf, (255, 0, 0), r.inflate(-40, -20), 2)

    def rects(self):
        top_rect = pygame.Rect(self.x, 0, PW, self.th).inflate(-40, -20)
        bottom_rect = pygame.Rect(self.x, self.th + GAP, PW, self.bh).inflate(-40, -20)
        return top_rect, bottom_rect
