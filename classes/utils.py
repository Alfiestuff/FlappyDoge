import pygame
from .settings import W, H, GW, GH

def make_grass_strip(grass_img):
    strip = pygame.Surface((W + GW, GH), pygame.SRCALPHA)
    for i in range(W // GW + 2):
        strip.blit(grass_img, (i * GW, 0))
    return strip

def draw_grass(surf, grass_strip, offset):
    surf.blit(grass_strip, (-(offset % GW), H - GH))
