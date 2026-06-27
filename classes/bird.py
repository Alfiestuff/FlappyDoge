import pygame
from .settings import H, FLAP, GRAV, MAX_FALL


class Bird:
    def __init__(self):
        self.x    = 100
        self.y    = float(H // 2)
        self.vel  = 0.0
        self.ang  = 0.0
        self.dead = False
        self.flash_timer = 0

        # Cache: angle -> (rotated_surf, half_w, half_h)
        # Stores half-sizes so blit position = (x - hw, y - hh) with no Rect allocation.
        self._rot_cache: dict[int, tuple] = {}

        # Collision rect updated in-place — bird.x never changes, only y does.
        self._rect = pygame.Rect(49, int(self.y) - 25, 102, 50)  # 100 - 51 = 49

    def flap(self):
        if not self.dead:
            self.vel = FLAP
            self.ang = -30.0

    def update(self):
        self.vel = min(self.vel + GRAV, MAX_FALL)
        self.y  += self.vel
        self.ang = max(min(self.ang + (3.0 if self.vel > 0 else -6.0), 90.0), -30.0)
        self._rect.y = int(self.y) - 25   # update in-place, no allocation

    def draw(self, surf, img):
        if self.flash_timer > 0:
            self.flash_timer -= 1
            if self.flash_timer % 6 >= 3:
                return

        angle = int(self.ang)
        if angle not in self._rot_cache:
            r = pygame.transform.rotate(img, -angle)
            self._rot_cache[angle] = (r, r.get_width() >> 1, r.get_height() >> 1)
        r, hw, hh = self._rot_cache[angle]
        surf.blit(r, (self.x - hw, int(self.y) - hh))

    def rect(self):
        return self._rect
