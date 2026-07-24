import pygame
import pygame._freetype
import sys
import random
from classes.bird import Bird
from classes.pipe import Pipe
from classes.utils import draw_grass, make_grass_strip, make_shadowed, load_hs, save_hs
from classes.settings import *
from classes.menu import Menu
from classes.options import Options

pygame.init()
pygame._freetype.init()
# DOUBLEBUF for double-buffered rendering; SCALED lets the logical W,H render
# size be auto-scaled to the real display — this is what makes arbitrary
# resolutions (and fullscreen at non-native sizes) work cleanly.
_flags = pygame.DOUBLEBUF | pygame.SCALED
if FULLSCREEN:
    _flags |= pygame.FULLSCREEN
screen = pygame.display.set_mode((W, H), _flags)
pygame.display.set_caption("Flappy Doge")
clock = pygame.time.Clock()

font_large = pygame._freetype.Font("./gui/fonts/pixel.ttf", 48)
font_med   = pygame._freetype.Font("./gui/fonts/pixel.ttf", 30)
font_small = pygame._freetype.Font("./gui/fonts/pixel.ttf", 20)

bird_img = pygame.transform.scale(
    pygame.image.load("Images/Doge.png").convert_alpha(), (BIRD_W, BIRD_H)
)
grass_img = pygame.transform.scale(
    pygame.image.load("Images/grass.png").convert_alpha(), (GW, GH)
)
grass_strip = make_grass_strip(grass_img)
pipe_img  = pygame.image.load("Images/pipe.png").convert_alpha()
sky_img   = pygame.transform.scale(
    pygame.image.load("Images/sky.png").convert(), (W, H - GH)
)

# convert() matches the screen's pixel format — blitting canvas→screen needs no conversion
canvas = pygame.Surface((W, H)).convert()

_BORDER = (20, 20, 20)


# ── FloatingText ─────────────────────────────────────────────────────────────
# Text surface rendered ONCE in __init__; only set_alpha() called each frame.

class FloatingText:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.life = self.max_life = 48
        self._surf = font_small.render("+1", (255, 230, 50))[0]
        self._hw   = self._surf.get_width() >> 1

    def update(self):
        self.y   -= 1.4
        self.life -= 1
        return self.life > 0

    def draw(self, surf):
        self._surf.set_alpha(int(255 * self.life / self.max_life))
        surf.blit(self._surf, (int(self.x) - self._hw, int(self.y)))


# ── main loop ─────────────────────────────────────────────────────────────────

def loop():
    bird  = Bird()
    pipes = [Pipe(W + i * SPACING) for i in range(3)]
    floats: list[FloatingText] = []

    score         = 0
    scroll        = 0.0
    speed         = float(SPEED)
    over          = False
    can_flap      = True
    show_hitboxes = False
    shake_timer   = 0
    new_record    = False
    flash_frame   = 0
    high_score    = load_hs()

    # ── pre-render game-over static elements (done once, blitted every over-frame) ──
    cy = H // 2 - 25

    go_title     = make_shadowed(font_large, "GAME OVER", (215, 45, 45))
    go_title_pos = (W // 2 - go_title.get_width() // 2, cy - 135)

    # Keyboard hint — no shadow needed, plain render
    hint_surf = font_small.render("[R] restart    [M] menu", (140, 140, 160))[0]
    hint_pos  = (W // 2 - hint_surf.get_width() // 2, cy + 52)

    # ── game-over panel ───────────────────────────────────────────────────────
    panel_w, panel_h = 520, 295
    panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    pygame.draw.rect(panel, (12, 12, 22, 225), (0, 0, panel_w, panel_h), border_radius=16)
    pygame.draw.rect(panel, (90, 90, 115, 255), (0, 0, panel_w, panel_h), 2, border_radius=16)
    panel_pos = (W // 2 - panel_w // 2, H // 2 - panel_h // 2 - 25)

    # ── overlay — regular surface + set_alpha is far faster than SRCALPHA ────
    overlay = pygame.Surface((W, H)).convert()
    overlay.fill((0, 0, 0))
    overlay.set_alpha(150)

    # ── speed bar ─────────────────────────────────────────────────────────────
    _SPD_X, _SPD_Y, _SPD_W = 18, 18, 110
    spd_lbl     = font_small.render("SPEED", (180, 180, 180))[0]
    spd_lbl_pos = (_SPD_X, _SPD_Y + 13)
    _SPD_BG     = (50, 50, 50)

    # ── pre-compute button data ───────────────────────────────────────────────
    # Shadow rects, hover/normal/shadow colours, and label surfaces computed
    # once here — nothing is allocated inside the hot loop.

    a_rect  = pygame.Rect(0, 0, 210, 50)
    a_rect.center = (W // 2 - 115, H // 2 + 105)
    a_srect = a_rect.move(0, 5)
    a_col   = (45, 150, 55)
    a_hov   = tuple(min(255, v + 35) for v in a_col)
    a_sha   = tuple(max(0,   v - 55) for v in a_col)
    a_lbl   = font_small.render("PLAY AGAIN", (255, 255, 255))[0]
    a_lpos  = (a_rect.centerx - a_lbl.get_width()  // 2,
               a_rect.centery - a_lbl.get_height() // 2)

    m_rect  = pygame.Rect(0, 0, 210, 50)
    m_rect.center = (W // 2 + 115, H // 2 + 105)
    m_srect = m_rect.move(0, 5)
    m_col   = (70, 70, 140)
    m_hov   = tuple(min(255, v + 35) for v in m_col)
    m_sha   = tuple(max(0,   v - 55) for v in m_col)
    m_lbl   = font_small.render("MENU", (255, 255, 255))[0]
    m_lpos  = (m_rect.centerx - m_lbl.get_width()  // 2,
               m_rect.centery - m_lbl.get_height() // 2)

    # ── score surface — updated only when score changes ───────────────────────
    score_surf = make_shadowed(font_med, "0", (255, 255, 255))
    score_x    = W // 2 - score_surf.get_width() // 2
    last_score = 0

    # ── game-over dynamic surfaces (built once inside kill()) ─────────────────
    go_score_surf = go_score_pos = None
    go_best_surf  = go_best_pos  = None
    go_nr_surf    = go_nr_pos    = None

    def kill():
        nonlocal over, shake_timer, high_score, new_record
        nonlocal go_score_surf, go_score_pos
        nonlocal go_best_surf,  go_best_pos
        nonlocal go_nr_surf,    go_nr_pos
        if not over:
            bird.dead        = True
            bird.flash_timer = 28
            over             = True
            shake_timer      = 20 if SCREEN_SHAKE else 0
            if score > high_score:
                high_score = score
                new_record = True
                save_hs(high_score)
            # Pre-render dynamic game-over text once at death time
            go_score_surf = make_shadowed(font_med, f"SCORE  {score}", (255, 255, 255))
            go_score_pos  = (W // 2 - go_score_surf.get_width() // 2, cy - 70)
            hs_col        = (255, 210, 0) if new_record else (190, 190, 190)
            go_best_surf  = make_shadowed(font_med, f"BEST   {high_score}", hs_col)
            go_best_pos   = (W // 2 - go_best_surf.get_width() // 2, cy - 25)
            if new_record:
                go_nr_surf = make_shadowed(font_small, "★  NEW RECORD!  ★", (255, 215, 0))
                go_nr_pos  = (W // 2 - go_nr_surf.get_width() // 2, cy + 22)

    # ── hot loop ──────────────────────────────────────────────────────────────
    while True:
        clock.tick(FPS)
        mx, my = pygame.mouse.get_pos()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                k = e.key
                if   k == pygame.K_SPACE and can_flap and not over:
                    bird.flap()
                    can_flap = False
                elif k == pygame.K_r and over:  return "restart"
                elif k == pygame.K_m and over:  return "menu"
                elif k == pygame.K_EQUALS:
                    show_hitboxes = not show_hitboxes
            elif e.type == pygame.KEYUP and e.key == pygame.K_SPACE:
                can_flap = True
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if over:
                    if a_rect.collidepoint(mx, my): return "restart"
                    if m_rect.collidepoint(mx, my): return "menu"
                else:
                    bird.flap()

        # update
        if not over:
            speed   = min(SPEED + score * SPEED_PER_POINT, MAX_SPEED)
            bird.update()
            scroll += speed

        if bird.y + 25 >= H - GH or bird.y - 25 <= 0:
            bird.y = min(max(bird.y, 25), H - GH - 25)
            kill()

        r = bird.rect()
        for p in pipes:
            if not over:
                p.update(speed)
            if not p.passed and p.x + PW < bird.x and not over:
                p.passed = True
                score   += 1
                floats.append(FloatingText(bird.x + 50, bird.y - 35))
            tr, br = p.rects()
            if r.colliderect(tr) or r.colliderect(br):
                kill()

        if pipes[0].x + PW < 0:
            pipes.pop(0)
            pipes.append(Pipe(pipes[-1].x + SPACING))

        floats = [f for f in floats if f.update()]

        # score surface — cheap re-render only on change
        if score != last_score:
            score_surf = make_shadowed(font_med, str(score), (255, 255, 255))
            score_x    = W // 2 - score_surf.get_width() // 2
            last_score = score

        # ── draw ─────────────────────────────────────────────────────────────
        canvas.blit(sky_img, (0, 0))

        for p in pipes:
            p.draw(canvas, pipe_img, show_hitboxes)

        draw_grass(canvas, grass_strip, scroll)
        bird.draw(canvas, bird_img)

        for f in floats:
            f.draw(canvas)

        canvas.blit(score_surf, (score_x, 18))

        if not over:
            spd_pct = (speed - SPEED) / (MAX_SPEED - SPEED) if MAX_SPEED > SPEED else 0.0
            pygame.draw.rect(canvas, _SPD_BG, (_SPD_X, _SPD_Y, _SPD_W, 10))
            if spd_pct > 0.0:
                r_c = int(50 + 200 * spd_pct)
                g_c = int(200 - 150 * spd_pct)
                pygame.draw.rect(canvas, (r_c, g_c, 40),
                                 (_SPD_X, _SPD_Y, max(4, int(_SPD_W * spd_pct)), 10))
            canvas.blit(spd_lbl, spd_lbl_pos)

        if SHOW_FPS:
            fps_surf = font_small.render(f"{int(clock.get_fps())} FPS", (255, 255, 0))[0]
            canvas.blit(fps_surf, (W - fps_surf.get_width() - 14, 14))

        if over:
            flash_frame += 1
            canvas.blit(overlay,     (0, 0))
            canvas.blit(panel,       panel_pos)
            canvas.blit(go_title,    go_title_pos)
            if go_score_surf: canvas.blit(go_score_surf, go_score_pos)
            if go_best_surf:  canvas.blit(go_best_surf,  go_best_pos)
            if go_nr_surf and (flash_frame // 18) % 2 == 0:
                canvas.blit(go_nr_surf, go_nr_pos)
            canvas.blit(hint_surf, hint_pos)

            # PLAY AGAIN
            c = a_hov if a_rect.collidepoint(mx, my) else a_col
            pygame.draw.rect(canvas, a_sha,   a_srect, border_radius=12)
            pygame.draw.rect(canvas, c,        a_rect,  border_radius=12)
            pygame.draw.rect(canvas, _BORDER,  a_rect, 2, border_radius=12)
            canvas.blit(a_lbl, a_lpos)

            # MENU
            c = m_hov if m_rect.collidepoint(mx, my) else m_col
            pygame.draw.rect(canvas, m_sha,   m_srect, border_radius=12)
            pygame.draw.rect(canvas, c,        m_rect,  border_radius=12)
            pygame.draw.rect(canvas, _BORDER,  m_rect, 2, border_radius=12)
            canvas.blit(m_lbl, m_lpos)

        # ── screen shake → flip ───────────────────────────────────────────────
        ox = oy = 0
        if shake_timer > 0:
            shake_timer -= 1
            i  = max(1, shake_timer // 3)
            ox = random.randint(-i, i)
            oy = random.randint(-i, i)

        if ox or oy:
            screen.fill((0, 0, 0))   # only fill when shake is actually active
        screen.blit(canvas, (ox, oy))
        pygame.display.flip()        # flip() is faster than update() for full-surface swap


# ── entry point ───────────────────────────────────────────────────────────────

while True:
    menu_result = Menu(screen).run()
    if menu_result == "options":
        Options(screen).run()
        continue

    while True:
        result = loop()
        if result == "menu":
            break
