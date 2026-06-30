import pygame
import pygame._freetype
import sys
from classes.settings import FPS, SPEED, GW, GH
from classes.utils import draw_grass, make_grass_strip, make_shadowed, save_hs, restart_app
from classes.config import load_config, save_config, RESOLUTIONS, NATIVE


class Options:
    """Settings screen: resolution / fullscreen / fps / shake / reset high score.

    Resolution and fullscreen only take effect after "APPLY & RESTART" because
    every surface elsewhere in the game is sized at import time from settings.W/H —
    re-execing the process is the simple, reliable way to apply a new size cleanly.
    """

    def __init__(self, screen):
        self.screen  = screen
        self.clock   = pygame.time.Clock()
        self.running = True
        self.W, self.H = screen.get_size()

        self.cfg = load_config()
        try:
            self.res_idx = RESOLUTIONS.index((self.cfg["width"], self.cfg["height"]))
        except ValueError:
            self.res_idx = RESOLUTIONS.index((1200, 600))

        self.fullscreen   = self.cfg["fullscreen"]
        self.show_fps     = self.cfg["show_fps"]
        self.screen_shake = self.cfg["screen_shake"]
        self._dirty       = False
        self._confirm_reset = 0

        self.sky = pygame.transform.scale(
            pygame.image.load("Images/sky.png").convert(),
            (self.W, self.H - GH)
        )
        grass_img = pygame.transform.scale(
            pygame.image.load("Images/grass.png").convert_alpha(), (GW, GH)
        )
        self._grass_strip = make_grass_strip(grass_img)
        self.scroll = 0.0

        self.font_title = pygame._freetype.Font("./gui/fonts/pixel.ttf", 42)
        self.font_row   = pygame._freetype.Font("./gui/fonts/pixel.ttf", 24)
        self.font_small = pygame._freetype.Font("./gui/fonts/pixel.ttf", 18)

        self._title_surf = make_shadowed(self.font_title, "OPTIONS", (255, 215, 40), offset=3)

        self._cx = self.W // 2
        self.rows_y = [self.H // 2 - 140 + i * 56 for i in range(4)]
        self._border = (20, 20, 20)

        # rects are computed in draw() since label widths depend on rendered text;
        # initialise to zero-rects so handle() never sees an undefined attribute
        z = pygame.Rect(0, 0, 0, 0)
        self.res_left = self.res_right = self.fs_rect = self.fps_rect = z
        self.shake_rect = self.reset_rect = self.apply_rect = self.back_rect = z

    def _label(self, font, text, color=(230, 230, 230)):
        return font.render(text, color)[0]

    def _toggle_color(self, on):
        return (45, 150, 60) if on else (140, 50, 50)

    def handle(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.running = False

            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos

                if self.res_left.collidepoint(mx, my):
                    self.res_idx = (self.res_idx - 1) % len(RESOLUTIONS)
                    self._dirty = True
                elif self.res_right.collidepoint(mx, my):
                    self.res_idx = (self.res_idx + 1) % len(RESOLUTIONS)
                    self._dirty = True
                elif self.fs_rect.collidepoint(mx, my):
                    self.fullscreen = not self.fullscreen
                    self._dirty = True
                elif self.fps_rect.collidepoint(mx, my):
                    self.show_fps = not self.show_fps
                    self._dirty = True
                elif self.shake_rect.collidepoint(mx, my):
                    self.screen_shake = not self.screen_shake
                    self._dirty = True
                elif self.reset_rect.collidepoint(mx, my):
                    if self._confirm_reset > 0:
                        save_hs(0)
                        self._confirm_reset = 0
                    else:
                        self._confirm_reset = 120  # ~2s window to confirm
                elif self.apply_rect.collidepoint(mx, my):
                    self.cfg["width"]        = RESOLUTIONS[self.res_idx][0]
                    self.cfg["height"]       = RESOLUTIONS[self.res_idx][1]
                    self.cfg["fullscreen"]   = self.fullscreen
                    self.cfg["show_fps"]     = self.show_fps
                    self.cfg["screen_shake"] = self.screen_shake
                    save_config(self.cfg)
                    restart_app()
                elif self.back_rect.collidepoint(mx, my):
                    self.running = False

        if self._confirm_reset > 0:
            self._confirm_reset -= 1

    def _toggle_row(self, y, label_text, value_on):
        cx = self._cx
        lbl = self._label(self.font_row, label_text)
        self.screen.blit(lbl, (cx - 260, y))
        rect = pygame.Rect(cx + 30, y - 6, 100, 36)
        pygame.draw.rect(self.screen, self._toggle_color(value_on), rect, border_radius=8)
        pygame.draw.rect(self.screen, self._border, rect, 2, border_radius=8)
        t = self._label(self.font_small, "ON" if value_on else "OFF", (255, 255, 255))
        self.screen.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))
        return rect

    def draw(self):
        surf = self.screen
        surf.blit(self.sky, (0, 0))
        draw_grass(surf, self._grass_strip, self.scroll)

        cx = self._cx
        surf.blit(self._title_surf, (cx - self._title_surf.get_width() // 2, 40))

        # Resolution row
        y0 = self.rows_y[0]
        lbl = self._label(self.font_row, "RESOLUTION")
        surf.blit(lbl, (cx - 260, y0))
        res_text = f"{RESOLUTIONS[self.res_idx][0]} x {RESOLUTIONS[self.res_idx][1]}"
        val = self._label(self.font_row, res_text, (255, 230, 120))
        self.res_left  = pygame.Rect(cx + 30,  y0 - 4, 30, 30)
        self.res_right = pygame.Rect(cx + 180, y0 - 4, 30, 30)
        pygame.draw.rect(surf, (60, 60, 80), self.res_left,  border_radius=6)
        pygame.draw.rect(surf, (60, 60, 80), self.res_right, border_radius=6)
        l_arrow = self._label(self.font_row, "<")
        r_arrow = self._label(self.font_row, ">")
        surf.blit(l_arrow, (self.res_left.centerx  - l_arrow.get_width()  // 2, self.res_left.centery  - l_arrow.get_height()  // 2))
        surf.blit(r_arrow, (self.res_right.centerx - r_arrow.get_width() // 2, self.res_right.centery - r_arrow.get_height() // 2))
        surf.blit(val, (cx + 70, y0))
        # Mark whether this preset matches the detected native resolution
        if NATIVE and RESOLUTIONS[self.res_idx] == NATIVE:
            tag = self._label(self.font_small, "NATIVE", (120, 220, 120))
            surf.blit(tag, (cx + 70, y0 + 22))

        # Show detected native resolution as a small hint below the label
        if NATIVE:
            native_hint = self._label(
                self.font_small,
                f"detected: {NATIVE[0]}x{NATIVE[1]}",
                (130, 130, 150),
            )
            surf.blit(native_hint, (cx - 260, y0 + 24))

        self.fs_rect    = self._toggle_row(self.rows_y[1], "FULLSCREEN",    self.fullscreen)
        self.fps_rect   = self._toggle_row(self.rows_y[2], "SHOW FPS",      self.show_fps)
        self.shake_rect = self._toggle_row(self.rows_y[3], "SCREEN SHAKE",  self.screen_shake)

        # Reset high score
        reset_y = self.rows_y[3] + 70
        self.reset_rect = pygame.Rect(cx - 110, reset_y, 220, 42)
        reset_label = "CONFIRM RESET?" if self._confirm_reset > 0 else "RESET HIGH SCORE"
        reset_col   = (180, 140, 30) if self._confirm_reset > 0 else (90, 90, 110)
        pygame.draw.rect(surf, reset_col, self.reset_rect, border_radius=10)
        pygame.draw.rect(surf, self._border, self.reset_rect, 2, border_radius=10)
        t = self._label(self.font_small, reset_label, (255, 255, 255))
        surf.blit(t, (self.reset_rect.centerx - t.get_width() // 2, self.reset_rect.centery - t.get_height() // 2))

        # Apply / Back
        btn_y = reset_y + 70
        self.apply_rect = pygame.Rect(cx - 230, btn_y, 220, 48)
        self.back_rect  = pygame.Rect(cx + 10,  btn_y, 220, 48)

        apply_col = (45, 150, 60) if self._dirty else (70, 70, 80)
        pygame.draw.rect(surf, apply_col, self.apply_rect, border_radius=10)
        pygame.draw.rect(surf, self._border, self.apply_rect, 2, border_radius=10)
        t = self._label(self.font_small, "APPLY & RESTART", (255, 255, 255))
        surf.blit(t, (self.apply_rect.centerx - t.get_width() // 2, self.apply_rect.centery - t.get_height() // 2))

        pygame.draw.rect(surf, (90, 90, 140), self.back_rect, border_radius=10)
        pygame.draw.rect(surf, self._border, self.back_rect, 2, border_radius=10)
        t = self._label(self.font_small, "BACK", (255, 255, 255))
        surf.blit(t, (self.back_rect.centerx - t.get_width() // 2, self.back_rect.centery - t.get_height() // 2))

        if self._dirty:
            hint = self._label(self.font_small, "changes apply after restart", (160, 160, 170))
            surf.blit(hint, (cx - hint.get_width() // 2, btn_y + 60))

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.scroll += SPEED
            self.handle()
            self.draw()
            pygame.display.flip()
