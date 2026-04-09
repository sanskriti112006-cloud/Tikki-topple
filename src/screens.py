import pygame
import math
from settings import *
from src.utils import draw_text, rounded_rect, shadow_rect, draw_glow_circle


# ── Reusable draw helpers ────────────────────────────────────────────────────

def _draw_tiki_cylinder_small(surface, cx, cy, w, h, color, outline=(25, 12, 4)):
    """Compact cylinder tiki for decorative use in menus."""
    cx, cy, w, h = int(cx), int(cy), int(w), int(h)
    hw = w // 2
    # Body
    body = pygame.Surface((w, h), pygame.SRCALPHA)
    for px in range(w):
        t = px / w
        shade = 0.52 + 0.48 * math.sin(t * math.pi)
        r = min(255, int(color[0] * shade))
        g = min(255, int(color[1] * shade))
        b = min(255, int(color[2] * shade))
        pygame.draw.line(body, (r, g, b, 255), (px, 0), (px, h))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=hw)
    body.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(body, (cx - hw, cy - h // 2))

    cap_h = max(3, h // 5)
    cap_c = tuple(min(255, c + 42) for c in color)
    pygame.draw.ellipse(surface, cap_c, (cx - hw, cy - h // 2, w, cap_h))
    pygame.draw.rect(surface, outline, (cx - hw, cy - h // 2, w, h), 2, border_radius=hw)

    # Eyes
    if w >= 10:
        ey = cy - h // 12
        for side in [-1, 1]:
            ex = cx + side * max(2, w // 5)
            pygame.draw.circle(surface, outline, (ex, ey), max(1, w // 8))
            pygame.draw.circle(surface, (230, 218, 160), (ex, ey), max(1, w // 8 - 1))
            pygame.draw.circle(surface, outline, (ex, ey), max(1, w // 10 - 1))
        # Mouth
        mw = max(3, w // 3)
        pygame.draw.arc(surface, outline,
                        (cx - mw // 2, cy + h // 8, mw, max(2, h // 8)),
                        math.pi * 0.1, math.pi * 0.9, 1)


def _draw_fire(surface, cx, cy, tick, scale=1.0):
    """Animated campfire."""
    for fi in range(6):
        fh = int((14 + 6 * math.sin(tick * 0.16 + fi * 1.1)) * scale)
        fx = cx + int(math.cos(fi * math.pi / 3) * 6 * scale)
        fy = cy
        for fph in range(fh):
            t = fph / fh
            fc = (min(255, int((255 - t * 60))),
                  min(255, int(178 * (1 - t * 0.8))), 10)
            pygame.draw.circle(surface, fc,
                               (fx, fy - fph), max(1, int((2.5 - t * 1.5) * scale)))
    pygame.draw.circle(surface, (255, 188, 28), (cx, cy), int(5 * scale))
    pygame.draw.circle(surface, (255, 75, 8), (cx, cy), int(3 * scale))


def _draw_large_tiki_statue(surface, cx, cy, scale=1.0):
    """Large decorative tiki idol statue (brown carved wood style like the board edge)."""
    cx, cy = int(cx), int(cy)
    w = int(60 * scale)
    h = int(110 * scale)
    hw = w // 2

    # Body/pillar
    body_c = (88, 52, 18)
    hi_c   = (115, 72, 28)
    shad_c = (55, 32, 10)
    border = (38, 22, 6)

    # Shadow
    ss = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
    pygame.draw.rect(ss, (0, 0, 0, 90), (5, 5, w, h), border_radius=8)
    surface.blit(ss, (cx - hw - 5, cy - h // 2 - 5))

    pygame.draw.rect(surface, body_c, (cx - hw, cy - h // 2, w, h), border_radius=8)
    pygame.draw.rect(surface, border, (cx - hw, cy - h // 2, w, h), 2, border_radius=8)

    # Highlight stripe
    pygame.draw.rect(surface, hi_c,
                     (cx - hw + 3, cy - h // 2 + 3, w // 3, h - 6), border_radius=4)

    # Headdress at top
    crown_h = int(22 * scale)
    crown_w = int(w * 1.2)
    pygame.draw.rect(surface, border,
                     (cx - crown_w // 2, cy - h // 2 - crown_h // 2,
                      crown_w, crown_h), border_radius=5)
    for ni in range(5):
        nx = cx - crown_w // 2 + ni * (crown_w // 5) + 2
        pygame.draw.rect(surface, body_c,
                         (nx, cy - h // 2 - crown_h // 2, crown_w // 5 - 2, crown_h // 2),
                         border_radius=3)

    # Face
    face_cy = cy - int(h * 0.12)
    eye_r = max(3, int(7 * scale))
    for side in [-1, 1]:
        ex = cx + side * int(14 * scale)
        ey = face_cy - int(10 * scale)
        pygame.draw.circle(surface, border, (ex, ey), eye_r + 1)
        pygame.draw.circle(surface, (220, 200, 140), (ex, ey), eye_r)
        pygame.draw.circle(surface, border, (ex, ey), eye_r - 1)
        # Brow
        brow_slant = side * int(4 * scale)
        pygame.draw.line(surface, border,
                         (ex - eye_r, ey - eye_r - 2 + brow_slant),
                         (ex + eye_r, ey - eye_r - 2 - brow_slant), 2)

    # Nose
    nw = int(14 * scale)
    nh = int(8 * scale)
    ny = face_cy
    pygame.draw.ellipse(surface, border, (cx - nw // 2, ny, nw, nh))
    pygame.draw.ellipse(surface, body_c, (cx - nw // 2 + 2, ny + 1, nw - 4, nh - 2))

    # Mouth
    mw = int(20 * scale)
    pygame.draw.arc(surface, border,
                    (cx - mw // 2, face_cy + int(12 * scale), mw, int(10 * scale)),
                    math.pi * 0.05, math.pi * 0.95, 2)
    # Teeth
    for ti in range(4):
        tx = cx - mw // 2 + int(mw * (ti + 0.5) / 5)
        pygame.draw.rect(surface, (218, 205, 155),
                         (tx, face_cy + int(12 * scale) + 1, max(2, int(3 * scale)),
                          max(2, int(4 * scale))))

    # Side ear discs
    for side in [-1, 1]:
        ex2 = cx + side * (hw + int(5 * scale))
        ey2 = face_cy - int(8 * scale)
        pygame.draw.circle(surface, border, (ex2, ey2), int(6 * scale))
        pygame.draw.circle(surface, body_c, (ex2, ey2), int(4 * scale))


class Screens:
    def __init__(self, ui):
        self.ui = ui
        self._tick = 0

    def _update(self):
        self._tick += 1

    @staticmethod
    def _lighten(color, amt):
        return tuple(min(255, c + amt) for c in color)

    @staticmethod
    def _darken(color, amt):
        return tuple(max(0, c - amt) for c in color)

    # ── Menu ─────────────────────────────────────────────────────────────
    def draw_menu(self, screen):
        self._update()
        t = self._tick

        # ── Sky background ──────────────────────────────────────────
        for y in range(HEIGHT):
            tf = y / HEIGHT
            r = int(118 + tf * 42)
            g = int(188 + tf * 22)
            b = int(228 - tf * 30)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # ── Grass/island bottom 45% ─────────────────────────────────
        grass_top = int(HEIGHT * 0.52)
        for y in range(grass_top, HEIGHT):
            tf = (y - grass_top) / (HEIGHT - grass_top)
            r = int(72 + tf * 22)
            g = int(132 + tf * 16)
            b = int(48 + tf * 10)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # Sandy beach strip
        sand_top = int(HEIGHT * 0.75)
        for y in range(sand_top, HEIGHT):
            tf = (y - sand_top) / (HEIGHT - sand_top)
            r = int(205 + tf * 14)
            g = int(175 + tf * 8)
            b = int(94 - tf * 8)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # Water strip
        water_top = int(HEIGHT * 0.88)
        for y in range(water_top, HEIGHT):
            tf = (y - water_top) / (HEIGHT - water_top)
            r = int(52 + tf * 18)
            g = int(142 + tf * 32)
            b = int(192 + tf * 28)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # Wave lines
        for wi in range(3):
            wy = water_top + 8 + wi * 10 + int(3 * math.sin(t * 0.04 + wi))
            for wx in range(0, WIDTH, 55):
                pygame.draw.arc(screen, (118, 198, 228),
                                (wx, wy - 3, 48, 8), 0, math.pi, 2)

        # ── Palm trees ──────────────────────────────────────────────
        self._draw_palms(screen, t)

        # ── Large tiki statues left and right ───────────────────────
        stat_y = int(HEIGHT * 0.62)
        _draw_large_tiki_statue(screen, 55, stat_y, scale=0.85)
        _draw_large_tiki_statue(screen, WIDTH - 55, stat_y, scale=0.85)

        # ── Campfires flanking ───────────────────────────────────────
        for fx, fy in [(130, int(HEIGHT * 0.74)), (WIDTH - 130, int(HEIGHT * 0.74))]:
            _draw_fire(screen, fx, fy, t)
            pygame.draw.ellipse(screen, (62, 38, 14), (fx - 16, fy - 3, 32, 9))

        # ── Decorative totem pole stack in background ────────────────
        pole_x = WIDTH // 2
        pole_y = int(HEIGHT * 0.56)
        pole_colors = [(220, 78, 138), (78, 158, 222), (48, 188, 168),
                       (255, 138, 28), (238, 208, 38)]
        for pi, pc in enumerate(pole_colors):
            py = pole_y + pi * 32 - len(pole_colors) * 16
            _draw_tiki_cylinder_small(screen, pole_x, py, 36, 30, pc)

        # ── Title banner — wooden sign ───────────────────────────────
        bann_w, bann_h = 620, 155
        bann_x = WIDTH // 2 - bann_w // 2
        bann_y = 32

        # Shadow
        bs = pygame.Surface((bann_w + 12, bann_h + 12), pygame.SRCALPHA)
        pygame.draw.rect(bs, (0, 0, 0, 148), (6, 6, bann_w, bann_h), border_radius=18)
        screen.blit(bs, (bann_x - 6, bann_y - 6))

        # Wood planks
        for by in range(bann_y, bann_y + bann_h, 17):
            idx = (by - bann_y) // 17
            pc = (88 + idx % 2 * 10, 56 + idx % 2 * 7, 18 + idx % 2 * 4)
            pr = pygame.Rect(bann_x, by, bann_w, min(17, bann_y + bann_h - by))
            pygame.draw.rect(screen, pc, pr)
        pygame.draw.rect(screen, (58, 36, 11), (bann_x, bann_y, bann_w, bann_h), border_radius=18)
        pygame.draw.rect(screen, (255, 195, 48), (bann_x, bann_y, bann_w, bann_h), 5, border_radius=18)
        pygame.draw.rect(screen, (188, 138, 28), (bann_x, bann_y, bann_w, bann_h), 2, border_radius=18)

        # Rope knots at corners
        for kx, ky in [(bann_x + 16, bann_y + 14),
                       (bann_x + bann_w - 16, bann_y + 14),
                       (bann_x + 16, bann_y + bann_h - 14),
                       (bann_x + bann_w - 16, bann_y + bann_h - 14)]:
            pygame.draw.circle(screen, (128, 88, 32), (kx, ky), 11)
            pygame.draw.circle(screen, (178, 132, 48), (kx, ky), 11, 2)
            pygame.draw.circle(screen, (88, 58, 18), (kx, ky), 6)

        wave_y = int(3 * math.sin(t * 0.04))
        draw_text(screen, "🌴  TIKI  TOPPLE  🌴",
                  self.ui.big_font, (255, 212, 52),
                  WIDTH // 2, bann_y + 58 + wave_y, center=True, shadow=True)
        draw_text(screen, "The Tactical Game of Totem Domination",
                  self.ui.small_font, (118, 232, 172),
                  WIDTH // 2, bann_y + 104, center=True)
        draw_text(screen, "2–4 Players  ·  Ages 10+",
                  self.ui.tiny_font, (178, 215, 148),
                  WIDTH // 2, bann_y + 128, center=True)

        # ── Option tiles — stone tablets like real card art ──────────
        opts = [
            ("2", "2 Players",   "Local Multiplayer",   (78, 128, 255)),
            ("3", "3 Players",   "Local Multiplayer",   (58, 195, 118)),
            ("4", "4 Players",   "Local Multiplayer",   (168, 98, 255)),
            ("A", "vs AI",       "Challenge the AI",    (255, 128, 38)),
            ("H", "How to Play", "View Rules",           (78, 208, 208)),
        ]

        tile_w, tile_h = 168, 148
        gap = 14
        total_w = len(opts) * tile_w + (len(opts) - 1) * gap
        start_x = WIDTH // 2 - total_w // 2
        tile_y = 216

        for i, (key, label, sublabel, color) in enumerate(opts):
            tx = start_x + i * (tile_w + gap)
            tile = pygame.Rect(tx, tile_y, tile_w, tile_h)
            hover = tile.collidepoint(pygame.mouse.get_pos())

            # Stone shadow
            ts = pygame.Surface((tile_w + 10, tile_h + 10), pygame.SRCALPHA)
            pygame.draw.rect(ts, (0, 0, 0, 128), (5, 5, tile_w, tile_h), border_radius=16)
            screen.blit(ts, (tile.x - 5, tile.y - 5))

            # Stone body
            for sy in range(tile_h):
                tf = sy / tile_h
                r2 = 36 + int(tf * 10) + (12 if hover else 0)
                g2 = 42 + int(tf * 8)  + (12 if hover else 0)
                b2 = 30 + int(tf * 6)  + (8  if hover else 0)
                pygame.draw.line(screen, (r2, g2, b2), (tile.x, tile.y + sy), (tile.right, tile.y + sy))
            pygame.draw.rect(screen, (30, 36, 24), tile, border_radius=16)

            # Tribe-colour border
            bw2 = 4 if hover else 3
            pygame.draw.rect(screen, color, tile, bw2, border_radius=16)
            pygame.draw.rect(screen, self._darken(color, 55),
                             tile.inflate(-bw2 * 2, -bw2 * 2), 1, border_radius=14)

            # Key medallion
            med_r = 26
            med_cx = tile.centerx
            med_cy = tile.y + 36
            if hover:
                for gr in range(9, 0, -2):
                    gs = pygame.Surface((med_r * 2 + gr * 4, med_r * 2 + gr * 4), pygame.SRCALPHA)
                    pygame.draw.circle(gs, (*color, 28),
                                       (med_r + gr * 2, med_r + gr * 2), med_r + gr)
                    screen.blit(gs, (med_cx - med_r - gr * 2, med_cy - med_r - gr * 2))
            pygame.draw.circle(screen, self._darken(color, 48), (med_cx + 3, med_cy + 3), med_r + 2)
            pygame.draw.circle(screen, self._darken(color, 28), (med_cx, med_cy), med_r + 2)
            pygame.draw.circle(screen, color, (med_cx, med_cy), med_r)
            pygame.draw.circle(screen, self._lighten(color, 58), (med_cx, med_cy), med_r, 2)
            draw_text(screen, key, self.ui.title_font, (255, 248, 228),
                      med_cx, med_cy, center=True, shadow=True)

            draw_text(screen, label, self.ui.font, (238, 232, 208),
                      tile.centerx, tile.y + 80, center=True, shadow=True)
            draw_text(screen, sublabel, self.ui.tiny_font, (148, 168, 138),
                      tile.centerx, tile.y + 106, center=True)

        # ── Tiki token row — like real game pieces ────────────────────
        tiki_y = tile_y + tile_h + 24
        tiki_row_colors = [
            (222, 78, 138), (78, 158, 222), (48, 188, 168),
            (255, 138, 28), (238, 208, 38), (168, 78, 222), (62, 182, 78)
        ]
        for idx, tc in enumerate(tiki_row_colors):
            tkx = WIDTH // 2 - 198 + idx * 66
            tky = tiki_y + int(4 * math.sin(t * 0.05 + idx * 0.72))
            _draw_tiki_cylinder_small(screen, tkx, tky, 32, 48, tc)

        draw_text(screen, "Press  ESC  to quit",
                  self.ui.tiny_font, (115, 138, 98), WIDTH // 2, HEIGHT - 22, center=True)

    def _draw_palms(self, screen, t):
        configs = [
            (32,  int(HEIGHT * 0.78), 1.05,  1),
            (WIDTH - 32, int(HEIGHT * 0.78), 0.92, -1),
            (88,  int(HEIGHT * 0.68), 0.62,  1),
            (WIDTH - 88, int(HEIGHT * 0.68), 0.62, -1),
        ]
        for px, py_b, scale, flip in configs:
            sway = int(4 * math.sin(t * 0.038 + px * 0.01) * flip)
            top = (px + sway, py_b - int(148 * scale))
            bot = (px, py_b)
            for ti in range(10):
                tf = ti / 10
                ttx = int(bot[0] + (top[0] - bot[0]) * tf)
                tty = int(bot[1] + (top[1] - bot[1]) * tf)
                tw = max(2, int((1 - tf) * 8 * scale))
                pygame.draw.circle(screen, (72 + ti * 3, 48 + ti * 2, 20), (ttx, tty), tw)
            for fi in range(8):
                angle = (-math.pi * 0.38 + fi * math.pi * 0.24) * flip
                flen = int((48 + fi * 4) * scale)
                fx = top[0] + int(math.cos(angle) * flen)
                fy = top[1] + int(math.sin(angle) * flen * 0.5)
                pygame.draw.line(screen, (36, 122, 46), top, (fx, fy), max(1, int(2 * scale)))
                for li in range(1, 5):
                    lx = top[0] + int(math.cos(angle) * flen * li / 5)
                    ly = top[1] + int(math.sin(angle) * flen * 0.5 * li / 5)
                    for la in [angle + math.pi * 0.28, angle - math.pi * 0.28]:
                        ll = int(12 * scale)
                        pygame.draw.line(screen, (50, 145, 55),
                                         (lx, ly),
                                         (lx + int(math.cos(la) * ll),
                                          ly + int(math.sin(la) * ll)), 1)

    # ── Rules ─────────────────────────────────────────────────────────────
    def draw_rules(self, screen, lines):
        self._update()
        t = self._tick

        # Same background as menu
        for y in range(HEIGHT):
            tf = y / HEIGHT
            pygame.draw.line(screen,
                             (int(118 + tf * 42), int(188 + tf * 22), int(228 - tf * 30)),
                             (0, y), (WIDTH, y))
        grass_top = int(HEIGHT * 0.58)
        for y in range(grass_top, HEIGHT):
            tf = (y - grass_top) / (HEIGHT - grass_top)
            pygame.draw.line(screen,
                             (int(72 + tf * 20), int(132 + tf * 14), int(48 + tf * 8)),
                             (0, y), (WIDTH, y))

        # Jungle foliage edge blobs
        for side_x in [0, WIDTH]:
            for bi in range(8):
                bx = side_x + int(math.sin(bi * 0.9 + t * 0.02) * 18) * (1 if side_x == 0 else -1)
                by = int(HEIGHT * 0.12) + bi * int(HEIGHT * 0.1)
                r2 = 28 + bi % 3 * 8
                pygame.draw.circle(screen, (38 + bi * 4, 108 + bi * 5, 32 + bi * 3), (bx, by), r2)

        # Title
        draw_text(screen, "📜  HOW  TO  PLAY",
                  self.ui.big_font, (255, 212, 52),
                  WIDTH // 2, 32, center=True, shadow=True)

        # Stone tablet panel
        pan_w = WIDTH - 208
        panel = pygame.Rect(WIDTH // 2 - pan_w // 2, 85, pan_w, HEIGHT - 158)

        ps = pygame.Surface((pan_w + 14, panel.height + 14), pygame.SRCALPHA)
        pygame.draw.rect(ps, (0, 0, 0, 158), (7, 7, pan_w, panel.height), border_radius=20)
        screen.blit(ps, (panel.x - 7, panel.y - 7))

        # Stone texture
        for py in range(panel.y, panel.bottom, 5):
            tf = (py - panel.y) / panel.height
            r3 = int(40 + tf * 12 + 3 * math.sin(py * 0.28))
            g3 = int(46 + tf * 10)
            b3 = int(32 + tf * 8)
            pygame.draw.line(screen, (r3, g3, b3), (panel.x, py), (panel.right, py))
        pygame.draw.rect(screen, (38, 44, 30), panel, border_radius=20)

        # Wood frame border
        pygame.draw.rect(screen, (108, 72, 26), panel, 5, border_radius=20)
        pygame.draw.rect(screen, (158, 112, 43), panel, 2, border_radius=20)

        # Decorative tiki face at top of panel
        for tx2, ty2 in [(panel.x + 28, panel.y + 28), (panel.right - 28, panel.y + 28)]:
            _draw_tiki_cylinder_small(screen, tx2, ty2, 28, 42, (98, 58, 20))

        # Rules lines
        y = panel.y + 36
        rule_colors = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, PINK]
        for idx, line in enumerate(lines):
            content = line.lstrip("• ").strip()
            rc = rule_colors[idx % len(rule_colors)]

            # Coloured bullet medallion
            med_x = panel.x + 32
            med_y = y + 11
            pygame.draw.circle(screen, self._darken(rc, 48), (med_x + 2, med_y + 2), 13)
            pygame.draw.circle(screen, rc, (med_x, med_y), 13)
            pygame.draw.circle(screen, self._lighten(rc, 58), (med_x, med_y), 13, 2)
            draw_text(screen, str(idx + 1), self.ui.tiny_font, (255, 250, 230),
                      med_x, med_y, center=True)

            # Text
            draw_text(screen, content, self.ui.font, (228, 222, 192),
                      panel.x + 56, y + 2)

            # Separator
            sep_y = y + 43
            if idx < len(lines) - 1:
                pygame.draw.line(screen, (62, 72, 46),
                                 (panel.x + 18, sep_y), (panel.right - 18, sep_y), 1)
            y += 50

        draw_text(screen, "BACKSPACE  —  Return to Menu",
                  self.ui.small_font, (98, 222, 158), WIDTH // 2, HEIGHT - 40, center=True)