import pygame
import pygame._freetype
import sys
import math
from classes.settings import *
from classes.utils import draw_grass, make_grass_strip, make_shadowed, load_hs


class Menu:
    def __init__(self, screen):
        self.screen  = screen
        self.clock   = pygame.time.Clock()
        self.scroll  = 0.0
        self.running = True
        self.result  = "play"
        self.frame   = 0
        self.W, self.H = screen.get_size()

        # ── images ───────────────────────────────────────────────────────────
        self.sky = pygame.transform.scale(
            pygame.image.load("Images/sky.png").convert(),
            (self.W, self.H - GH)
        )
        grass_img = pygame.transform.scale(
            pygame.image.load("Images/grass.png").convert_alpha(),
            (GW, GH)
        )
        self._grass_strip = make_grass_strip(grass_img)

        raw  = pygame.image.load("Images/Doge.png").convert_alpha()
        size = 130
        ratio = raw.get_height() / raw.get_width()
        self.doge      = pygame.transform.scale(raw, (size, int(size * ratio)))
        self._doge_hw  = self.doge.get_width()  >> 1
        self._doge_hh  = self.doge.get_height() >> 1
        self._doge_cx  = int(self.W * 0.77)
        self._doge_base_y = self.H // 2 - 50

        # ── fonts ─────────────────────────────────────────────────────────────
        font_title = pygame._freetype.Font("./gui/fonts/pixel.ttf", 54)
        font_btn   = pygame._freetype.Font("./gui/fonts/pixel.ttf", 26)
        font_small = pygame._freetype.Font("./gui/fonts/pixel.ttf", 18)

        cx = self.W // 2

        # ── pre-render title (shadow composited in; only y-position changes) ──
        self._title_surf = make_shadowed(font_title, "FLAPPY DOGE", (255, 215, 40), offset=3)
        self._title_hw   = self._title_surf.get_width()  >> 1
        self._title_hh   = self._title_surf.get_height() >> 1
        self._title_cx   = cx
        self._title_base_y = self.H // 4 - 10

        # ── pre-render high score (static during menu) ────────────────────────
        hs_val    = load_hs()
        hs_text   = f"BEST: {hs_val}" if hs_val > 0 else "NO RECORD YET"
        self._hs_surf = font_small.render(hs_text, (210, 210, 210))[0]
        self._hs_hw   = self._hs_surf.get_width() >> 1

        # ── pre-render hint (set_alpha each frame, no re-render) ─────────────
        self._hint_surf = font_small.render("SPACE or CLICK to play", (255, 255, 255))[0]
        self._hint_x    = cx - (self._hint_surf.get_width() >> 1)
        self._hint_y    = self.H // 2 + 14

        # ── button pre-computation ────────────────────────────────────────────
        self.play_rect    = pygame.Rect(0, 0, 190, 52)
        self.options_rect = pygame.Rect(0, 0, 190, 52)
        self.quit_rect    = pygame.Rect(0, 0, 190, 52)
        self.play_rect.center    = (cx, self.H // 2 + 60)
        self.options_rect.center = (cx, self.H // 2 + 122)
        self.quit_rect.center    = (cx, self.H // 2 + 184)

        self._play_srect = self.play_rect.move(0, 5)
        self._play_col   = (45, 155, 55)
        self._play_hov   = tuple(min(255, v + 35) for v in self._play_col)
        self._play_sha   = tuple(max(0,   v - 55) for v in self._play_col)
        self._play_lbl   = font_btn.render("PLAY", (255, 255, 255))[0]
        self._play_lpos  = (self.play_rect.centerx - (self._play_lbl.get_width()  >> 1),
                            self.play_rect.centery - (self._play_lbl.get_height() >> 1))

        self._opt_srect = self.options_rect.move(0, 5)
        self._opt_col   = (60, 90, 160)
        self._opt_hov   = tuple(min(255, v + 35) for v in self._opt_col)
        self._opt_sha   = tuple(max(0,   v - 55) for v in self._opt_col)
        self._opt_lbl   = font_btn.render("OPTIONS", (255, 255, 255))[0]
        self._opt_lpos  = (self.options_rect.centerx - (self._opt_lbl.get_width()  >> 1),
                           self.options_rect.centery - (self._opt_lbl.get_height() >> 1))

        self._quit_srect = self.quit_rect.move(0, 5)
        self._quit_col   = (155, 45, 45)
        self._quit_hov   = tuple(min(255, v + 35) for v in self._quit_col)
        self._quit_sha   = tuple(max(0,   v - 55) for v in self._quit_col)
        self._quit_lbl   = font_btn.render("QUIT", (255, 255, 255))[0]
        self._quit_lpos  = (self.quit_rect.centerx - (self._quit_lbl.get_width()  >> 1),
                            self.quit_rect.centery - (self._quit_lbl.get_height() >> 1))

        self._border = (20, 20, 20)

    def handle(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN):
                self.result  = "play"
                self.running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.play_rect.collidepoint(e.pos):
                    self.result  = "play"
                    self.running = False
                elif self.options_rect.collidepoint(e.pos):
                    self.result  = "options"
                    self.running = False
                elif self.quit_rect.collidepoint(e.pos):
                    pygame.quit()
                    sys.exit()

    def draw(self):
        surf = self.screen
        surf.blit(self.sky, (0, 0))
        draw_grass(surf, self._grass_strip, self.scroll)

        # Doge — bouncing, avoids get_rect() by using pre-computed half-sizes
        doge_y = self._doge_base_y + int(math.sin(self.frame * 0.045) * 14)
        surf.blit(self.doge, (self._doge_cx - self._doge_hw, doge_y - self._doge_hh))

        # Title — y-position varies, x is fixed
        title_y = self._title_base_y + int(math.sin(self.frame * 0.035) * 9)
        surf.blit(self._title_surf, (self._title_cx - self._title_hw, title_y))

        # High score — follows title y
        surf.blit(self._hs_surf, (self._title_cx - self._hs_hw, title_y + 70))

        # Pulsing hint — just set_alpha, no re-render
        self._hint_surf.set_alpha(int(160 + 95 * math.sin(self.frame * 0.07)))
        surf.blit(self._hint_surf, (self._hint_x, self._hint_y))

        # Buttons — all colours and label positions pre-computed
        mx, my = pygame.mouse.get_pos()

        c = self._play_hov if self.play_rect.collidepoint(mx, my) else self._play_col
        pygame.draw.rect(surf, self._play_sha,  self._play_srect, border_radius=12)
        pygame.draw.rect(surf, c,               self.play_rect,   border_radius=12)
        pygame.draw.rect(surf, self._border,    self.play_rect, 2, border_radius=12)
        surf.blit(self._play_lbl, self._play_lpos)

        c = self._opt_hov if self.options_rect.collidepoint(mx, my) else self._opt_col
        pygame.draw.rect(surf, self._opt_sha,   self._opt_srect, border_radius=12)
        pygame.draw.rect(surf, c,               self.options_rect,   border_radius=12)
        pygame.draw.rect(surf, self._border,    self.options_rect, 2, border_radius=12)
        surf.blit(self._opt_lbl, self._opt_lpos)

        c = self._quit_hov if self.quit_rect.collidepoint(mx, my) else self._quit_col
        pygame.draw.rect(surf, self._quit_sha,  self._quit_srect, border_radius=12)
        pygame.draw.rect(surf, c,               self.quit_rect,   border_radius=12)
        pygame.draw.rect(surf, self._border,    self.quit_rect, 2, border_radius=12)
        surf.blit(self._quit_lbl, self._quit_lpos)

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.frame  += 1
            self.scroll += SPEED
            self.handle()
            self.draw()
            pygame.display.flip()
        return self.result
