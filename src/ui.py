import pygame
import math
import random as _rng
from settings import *
from src.utils import draw_text, rounded_rect, shadow_rect, draw_glow_circle, draw_pill

# ── Stable scattered offsets for stone nodes ────────────────────────────────
_STONE_OFFSETS = [(_rng.Random(i * 7 + 1).uniform(-16, 16),
                   _rng.Random(i * 7 + 3).uniform(-12, 12))
                  for i in range(40)]


def _build_node_positions(play_x, play_y, play_w, play_h, count):
    """Winding 3-column path from bottom to top like the real Tiki Topple board."""
    positions = []
    col_xs = [play_x + play_w * 0.12,
              play_x + play_w * 0.42,
              play_x + play_w * 0.70]
    usable_h = play_h * 0.68
    rows = (count + 2) // 3
    row_h = usable_h / max(rows, 1)
    base_y = play_y + play_h * 0.86

    for i in range(count):
        col = i % 3
        row = i // 3
        cx = col_xs[col] + _STONE_OFFSETS[i][0]
        cy = base_y - row * row_h + _STONE_OFFSETS[i][1]
        positions.append((cx, cy))
    return positions


def draw_tiki_cylinder(surface, cx, cy, w, h, color, outline=(25, 12, 4), highlight=False):
    """Cylindrical tiki token — matches the real game's stacked coloured cylinders."""
    cx, cy, w, h = int(cx), int(cy), int(w), int(h)
    hw = w // 2

    # Glow ring for top/active token
    if highlight:
        for gr in range(12, 0, -2):
            gs = pygame.Surface((w + gr * 4, h + gr * 4), pygame.SRCALPHA)
            pygame.draw.rect(gs, (*color, 20),
                             (gr * 2, gr * 2, w, h), border_radius=hw)
            surface.blit(gs, (cx - hw - gr * 2, cy - h // 2 - gr * 2))

    # Drop shadow
    ss = pygame.Surface((w + 8, h + 8), pygame.SRCALPHA)
    pygame.draw.rect(ss, (0, 0, 0, 100), (4, 4, w, h), border_radius=hw)
    surface.blit(ss, (cx - hw - 4, cy - h // 2 - 4))

    # Body with left-to-right shading for cylindrical 3D look
    body = pygame.Surface((w, h), pygame.SRCALPHA)
    for px in range(w):
        t = px / w
        shade = 0.55 + 0.45 * math.sin(t * math.pi)
        r = min(255, int(color[0] * shade))
        g = min(255, int(color[1] * shade))
        b = min(255, int(color[2] * shade))
        pygame.draw.line(body, (r, g, b, 255), (px, 0), (px, h))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=hw)
    body.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(body, (cx - hw, cy - h // 2))

    # Top ellipse cap (lighter)
    cap_h = max(4, h // 5)
    cap_c = tuple(min(255, c + 45) for c in color)
    pygame.draw.ellipse(surface, cap_c, (cx - hw, cy - h // 2, w, cap_h))
    pygame.draw.ellipse(surface, outline, (cx - hw, cy - h // 2, w, cap_h), 1)

    # Bottom ellipse (darker)
    bot_c = tuple(max(0, c - 45) for c in color)
    pygame.draw.ellipse(surface, bot_c,
                        (cx - hw, cy + h // 2 - cap_h // 2, w, cap_h))

    # Outline
    pygame.draw.rect(surface, outline, (cx - hw, cy - h // 2, w, h), 2, border_radius=hw)

    # ── Tiki face carved on cylinder ─────────────────────────────
    if w < 14:
        return  # too small to draw face

    fc_cx = cx
    fc_cy = cy + h // 12

    eye_sep = max(3, w // 5)
    eye_rx  = max(2, w // 8)
    eye_ry  = max(2, h // 9)
    eye_y   = fc_cy - h // 9

    for side in [-1, 1]:
        ex = fc_cx + side * eye_sep
        ey = eye_y
        pygame.draw.ellipse(surface, outline,
                            (ex - eye_rx - 1, ey - eye_ry - 1,
                             (eye_rx + 1) * 2, (eye_ry + 1) * 2))
        pygame.draw.ellipse(surface, (240, 225, 170),
                            (ex - eye_rx, ey - eye_ry, eye_rx * 2, eye_ry * 2))
        pygame.draw.circle(surface, outline, (ex, ey), max(1, eye_rx - 1))
        # Angry brow
        brow_slant = side * max(1, h // 15)
        pygame.draw.line(surface, outline,
                         (ex - eye_rx, ey - eye_ry - 2 + brow_slant),
                         (ex + eye_rx, ey - eye_ry - 2 - brow_slant), 2)

    # Nose
    nw = max(3, w // 5)
    nh = max(2, h // 11)
    ny = fc_cy + h // 22
    pygame.draw.ellipse(surface, outline, (fc_cx - nw // 2, ny, nw, nh))
    pygame.draw.ellipse(surface, tuple(min(255, c + 25) for c in color),
                        (fc_cx - nw // 2 + 1, ny + 1, nw - 2, nh - 2))

    # Mouth grimace
    mw = max(4, w // 3)
    mh = max(2, h // 9)
    my = fc_cy + h // 5
    pygame.draw.arc(surface, outline,
                    (fc_cx - mw // 2, my, mw, mh),
                    math.pi * 0.1, math.pi * 0.9, 2)
    # Teeth
    tw = max(1, mw // 6)
    for ti in range(4):
        tx = fc_cx - mw // 2 + int(mw * (ti + 0.5) / 5)
        pygame.draw.rect(surface, (230, 218, 165),
                         (tx, my + 1, tw, max(2, mh // 2)))

    # Headdress notches at top
    hn_y = cy - h // 2 + cap_h // 2
    for ci in range(5):
        nx2 = cx - hw + ci * (w // 5) + w // 10
        pygame.draw.rect(surface, outline, (nx2 - 1, hn_y, 3, max(2, cap_h // 2)))


def draw_stone_node(surface, cx, cy, r, number, is_finish=False, is_start=False, tick=0):
    """Stone circle node with fire ring — exactly like the board game stones."""
    cx, cy = int(cx), int(cy)

    # Fire/torch ring (except plain start)
    if not is_start:
        fire_count = 7 if is_finish else 6
        fire_r = r + 15
        for fi in range(fire_count):
            angle = (fi / fire_count) * math.pi * 2 + tick * 0.035
            fx = cx + int(math.cos(angle) * fire_r)
            fy = cy + int(math.sin(angle) * fire_r * 0.65)
            fh = int(11 + 5 * math.sin(tick * 0.2 + fi * 1.05))
            for fph in range(fh):
                t = fph / fh
                fc = (min(255, 255 - int(t * 55)),
                      min(255, int(170 * (1 - t))), 8)
                pygame.draw.circle(surface, fc, (fx, fy - fph), max(1, int(2.8 - t * 1.8)))
            pygame.draw.circle(surface, (255, 205, 45), (fx, fy), 3)
            pygame.draw.circle(surface, (255, 120, 10), (fx, fy), 2)

    # Drop shadow
    ss = pygame.Surface((r * 3, r * 3), pygame.SRCALPHA)
    pygame.draw.circle(ss, (0, 0, 0, 90), (r + 3, r + 4), r)
    surface.blit(ss, (cx - r - 3, cy - r - 3))

    # Stone colours
    if is_finish:
        base_c = (55, 32, 14)
        face_c = (78, 50, 24)
        hi_c   = (105, 72, 38)
        bord_c = (255, 168, 28)
    elif is_start:
        base_c = (38, 72, 38)
        face_c = (52, 98, 50)
        hi_c   = (78, 138, 72)
        bord_c = (128, 220, 96)
    else:
        # Classic grey stone
        base_c = (75, 78, 72)
        face_c = (100, 104, 96)
        hi_c   = (125, 130, 120)
        bord_c = (155, 162, 150)

    # Stone body
    pygame.draw.circle(surface, base_c, (cx + 2, cy + 2), r)
    pygame.draw.circle(surface, face_c, (cx, cy), r)

    # Highlight on upper-left quadrant
    hs = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
    pygame.draw.circle(hs, (*hi_c, 100), (r + 2, r + 2), r)
    pygame.draw.circle(hs, (0, 0, 0, 0), (r + 7, r + 7), r)
    surface.blit(hs, (cx - r - 2, cy - r - 2))

    # Border ring
    pygame.draw.circle(surface, bord_c, (cx, cy), r, 2)

    # Number text — white, bold
    nfont = pygame.font.SysFont("arialblack", max(9, r - 3))
    if is_finish:
        nfont2 = pygame.font.SysFont("arialblack", max(7, r - 6))
        lbl = nfont2.render("END", True, (255, 208, 55))
        sh_lbl = nfont2.render("END", True, (20, 10, 2))
    elif is_start:
        nfont2 = pygame.font.SysFont("arialblack", max(7, r - 6))
        lbl = nfont2.render("START", True, (198, 255, 175))
        sh_lbl = nfont2.render("START", True, (15, 30, 12))
    else:
        lbl = nfont.render(str(number), True, (242, 246, 235))
        sh_lbl = nfont.render(str(number), True, (25, 25, 20))

    lr = lbl.get_rect(center=(cx, cy))
    surface.blit(sh_lbl, (lr.x + 1, lr.y + 1))
    surface.blit(lbl, lr)


class UI:
    def __init__(self):
        pygame.font.init()
        self.big_font   = pygame.font.SysFont("arialblack", 36)
        self.title_font = pygame.font.SysFont("arialblack", 24)
        self.font       = pygame.font.SysFont("arial", 19)
        self.small_font = pygame.font.SysFont("arial", 15)
        self.tiny_font  = pygame.font.SysFont("arial", 12)
        self.label_font = pygame.font.SysFont("arialblack", 12)

        self._tick = 0
        self._node_positions = None

    def tick(self):
        self._tick += 1

    def _get_nodes(self):
        if self._node_positions is None:
            self._node_positions = _build_node_positions(
                PLAY_X, PLAY_Y, PLAY_W, PLAY_H, TRACK_LENGTH + 1)
        return self._node_positions

    # ── Background: tropical island ────────────────────────────────────
    def draw_background(self, screen):
        # Sky — light blue like the box art
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(125 + t * 35)
            g = int(195 + t * 15)
            b = int(225 - t * 25)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

        # Side wood panels
        for panel_rect in [
            pygame.Rect(2, TOP_BAR_H + 2, LEFT_PANEL_W - 4, HEIGHT - TOP_BAR_H - 4),
            pygame.Rect(WIDTH - RIGHT_PANEL_W + 2, TOP_BAR_H + 2,
                        RIGHT_PANEL_W - 4, HEIGHT - TOP_BAR_H - 4),
        ]:
            self._draw_wood_panel(screen, panel_rect)

        # Bottom bar
        self._draw_wood_panel(screen,
            pygame.Rect(PLAY_X, HEIGHT - BOTTOM_BAR_H - 2, PLAY_W, BOTTOM_BAR_H))

        # ── Play area: green jungle island ────────────────────────
        pr = pygame.Rect(PLAY_X, PLAY_Y, PLAY_W, PLAY_H)

        # Grass gradient
        grass = pygame.Surface((PLAY_W, PLAY_H), pygame.SRCALPHA)
        for gy in range(PLAY_H):
            t = gy / PLAY_H
            r = int(75 + t * 25)
            g = int(138 + t * 18)
            b = int(52 + t * 12)
            pygame.draw.line(grass, (r, g, b, 255), (0, gy), (PLAY_W, gy))
        gmask = pygame.Surface((PLAY_W, PLAY_H), pygame.SRCALPHA)
        pygame.draw.rect(gmask, (255, 255, 255, 255), (0, 0, PLAY_W, PLAY_H), border_radius=18)
        grass.blit(gmask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        screen.blit(grass, pr.topleft)

        # Sandy beach lower third
        beach_y = PLAY_Y + int(PLAY_H * 0.58)
        beach_h = int(PLAY_H * 0.28)
        beach = pygame.Surface((PLAY_W, beach_h), pygame.SRCALPHA)
        for by in range(beach_h):
            t = by / beach_h
            pygame.draw.line(beach, (208 + int(t * 12), 178 + int(t * 8), 98 - int(t * 8), 210),
                             (0, by), (PLAY_W, by))
        screen.blit(beach, (PLAY_X, beach_y))

        # Water strip at bottom
        water_y = PLAY_Y + int(PLAY_H * 0.82)
        water_h = PLAY_H - int(PLAY_H * 0.82)
        for wy in range(water_h):
            t = wy / water_h
            wc = (int(55 + t * 20), int(145 + t * 35), int(195 + t * 30))
            pygame.draw.line(screen, wc, (PLAY_X, water_y + wy), (PLAY_X + PLAY_W, water_y + wy))
        # Wave lines
        for wi in range(3):
            wy = water_y + 8 + wi * 12 + int(3 * math.sin(self._tick * 0.04 + wi))
            for wx in range(PLAY_X, PLAY_X + PLAY_W, 52):
                pygame.draw.arc(screen, (120, 200, 230),
                                (wx, wy - 3, 46, 8), 0, math.pi, 2)

        # Play area border — like the board's edge
        pygame.draw.rect(screen, (48, 108, 38), pr, 3, border_radius=18)
        pygame.draw.rect(screen, (78, 150, 55), pr, 1, border_radius=18)

        # Jungle foliage blobs at top corners of play area
        for (bx, by) in [(PLAY_X + 20, PLAY_Y + 20), (PLAY_X + PLAY_W - 20, PLAY_Y + 20)]:
            for bi in range(5):
                bangle = bi * math.pi / 4
                br = 22 + bi * 4
                bcx = bx + int(math.cos(bangle) * 15)
                bcy = by + int(math.sin(bangle) * 10)
                pygame.draw.circle(screen, (42 + bi * 5, 115 + bi * 8, 35 + bi * 4),
                                   (bcx, bcy), br)

    def _draw_wood_panel(self, screen, rect):
        for py in range(rect.y, rect.bottom, 15):
            idx = (py - rect.y) // 15
            c = (52 + idx % 2 * 9, 33 + idx % 2 * 5, 11 + idx % 2 * 3)
            pr2 = pygame.Rect(rect.x, py, rect.width, min(15, rect.bottom - py))
            pygame.draw.rect(screen, c, pr2)
        pygame.draw.rect(screen, (44, 27, 8), rect, border_radius=13)
        pygame.draw.rect(screen, (118, 78, 28), rect, 3, border_radius=13)
        pygame.draw.rect(screen, (155, 110, 42), rect, 1, border_radius=13)

    # ── Top Bar ─────────────────────────────────────────────────────────
    def draw_top_bar(self, screen, turn, player_name, max_turns):
        for y in range(TOP_BAR_H):
            t = y / TOP_BAR_H
            pygame.draw.line(screen,
                             (int(68 + t * 14), int(43 + t * 9), int(14 + t * 4)),
                             (0, y), (WIDTH, y))
        for gx in range(0, WIDTH, 85):
            pygame.draw.line(screen, (78, 50, 16), (gx, 0), (gx + 28, TOP_BAR_H), 1)
        pygame.draw.line(screen, (32, 20, 6), (0, TOP_BAR_H - 1), (WIDTH, TOP_BAR_H - 1), 3)
        pygame.draw.line(screen, (145, 102, 38), (0, 0), (WIDTH, 0), 2)

        wave = int(2 * math.sin(self._tick * 0.04))
        draw_text(screen, "🌴 TIKI TOPPLE", self.title_font, (255, 208, 48),
                  20, 7 + wave, shadow=True)
        draw_text(screen, "Island Dominion", self.small_font, (115, 225, 158), 22, 35)

        # Turn bar
        bw = 275
        bx = WIDTH // 2 - bw // 2
        pygame.draw.rect(screen, (38, 24, 7), (bx, 21, bw, 16), border_radius=8)
        pygame.draw.rect(screen, (98, 62, 18), (bx, 21, bw, 16), 2, border_radius=8)
        fw = max(6, int(bw * turn / max_turns))
        pygame.draw.rect(screen, (255, 148, 18), (bx, 21, fw, 16), border_radius=8)
        # Glow on fill
        gs = pygame.Surface((fw, 7), pygame.SRCALPHA)
        gs.fill((255, 255, 255, 55))
        screen.blit(gs, (bx, 22))
        draw_text(screen, f"Turn  {turn} / {max_turns}", self.tiny_font,
                  (255, 238, 188), WIDTH // 2, 29, center=True)

        badge = pygame.Rect(WIDTH - 272, 8, 252, TOP_BAR_H - 16)
        pygame.draw.rect(screen, (52, 33, 9), badge, border_radius=10)
        pygame.draw.rect(screen, (158, 108, 33), badge, 2, border_radius=10)
        draw_text(screen, "ACTIVE PLAYER", self.tiny_font, (178, 142, 58),
                  badge.centerx, badge.y + 9, center=True)
        draw_text(screen, player_name, self.font, (255, 238, 188),
                  badge.centerx, badge.y + 27, center=True, shadow=True)

    # ── Left Player Panel ────────────────────────────────────────────────
    def draw_player_panel(self, screen, players, current_player_id):
        panel = pygame.Rect(6, TOP_BAR_H + 6, LEFT_PANEL_W - 4, HEIGHT - TOP_BAR_H - 12)
        draw_text(screen, "🗿 PLAYERS", self.label_font, (255, 208, 58),
                  panel.centerx, panel.y + 13, center=True)
        pygame.draw.line(screen, (138, 98, 32),
                         (panel.x + 8, panel.y + 29), (panel.right - 8, panel.y + 29), 2)

        card_h = 88
        gap = 7
        sy = panel.y + 36

        for idx, p in enumerate(players):
            card = pygame.Rect(panel.x + 5, sy + idx * (card_h + gap),
                               panel.width - 10, card_h)
            is_active = (p.player_id == current_player_id)

            if is_active:
                for bw in range(5, 0, -1):
                    gs = pygame.Surface((card.width + bw * 2, card.height + bw * 2), pygame.SRCALPHA)
                    pygame.draw.rect(gs, (*p.color, 35 + bw * 9),
                                     (0, 0, card.width + bw * 2, card.height + bw * 2),
                                     border_radius=13)
                    screen.blit(gs, (card.x - bw, card.y - bw))
                pygame.draw.rect(screen, (33, 21, 7), card, border_radius=11)
                pygame.draw.rect(screen, p.color, card, 3, border_radius=11)
            else:
                pygame.draw.rect(screen, (38, 26, 9), card, border_radius=11)
                pygame.draw.rect(screen, (98, 67, 23), card, 1, border_radius=11)

            # Mini tiki cylinder token
            draw_tiki_cylinder(screen, card.x + 22, card.centery,
                               20, 36, p.color, highlight=is_active)

            draw_text(screen, p.name, self.small_font, (255, 238, 198),
                      card.x + 46, card.y + 8, shadow=True)
            draw_text(screen, "🤖 AI" if p.is_ai else "👤 Human",
                      self.tiny_font, (158, 198, 128), card.x + 46, card.y + 26)
            draw_text(screen, f"Score: {p.score}", self.small_font,
                      (255, 198, 48), card.x + 46, card.y + 44)

            bar = pygame.Rect(card.x + 46, card.y + 65, card.width - 56, 8)
            pygame.draw.rect(screen, (23, 14, 4), bar, border_radius=4)
            pygame.draw.rect(screen, (88, 58, 18), bar, 1, border_radius=4)
            frac = min(p.score / 40, 1.0)
            if frac > 0:
                fb = pygame.Rect(bar.x, bar.y, max(4, int(bar.width * frac)), 8)
                pygame.draw.rect(screen, p.color, fb, border_radius=4)

            if is_active:
                pts = [(card.x + 3, card.centery - 6),
                       (card.x + 3, card.centery + 6),
                       (card.x + 10, card.centery)]
                pygame.draw.polygon(screen, (255, 208, 28), pts)

    # ── Right Log Panel ──────────────────────────────────────────────────
    def draw_log(self, screen, logs):
        panel = pygame.Rect(WIDTH - RIGHT_PANEL_W + 5, TOP_BAR_H + 6,
                            RIGHT_PANEL_W - 11, HEIGHT - TOP_BAR_H - 12)
        draw_text(screen, "📜 GAME LOG", self.label_font, (255, 208, 58),
                  panel.centerx, panel.y + 13, center=True)
        pygame.draw.line(screen, (138, 98, 32),
                         (panel.x + 8, panel.y + 29), (panel.right - 8, panel.y + 29), 2)

        y = panel.y + 36
        visible = logs[-15:]
        for i, line in enumerate(visible):
            is_new = (i == len(visible) - 1)
            color = (128, 242, 162) if is_new else (168, 152, 118)
            blt = "🔥" if is_new else "·"
            short = line if len(line) <= 26 else line[:23] + "..."
            draw_text(screen, f"{blt} {short}", self.tiny_font, color, panel.x + 10, y)
            y += 24

    # ── Bottom Action Bar ────────────────────────────────────────────────
    def draw_bottom_panel(self, screen, current_power):
        bar = pygame.Rect(PLAY_X, HEIGHT - BOTTOM_BAR_H - 2, PLAY_W, BOTTOM_BAR_H)
        draw_text(screen, "CHOOSE  ACTION", self.label_font, (255, 208, 58),
                  bar.x + 14, bar.y + 11)
        if current_power:
            pname = current_power.replace("_", " ").title()
            draw_text(screen, f"⚡  Power ready:  {pname}",
                      self.small_font, (255, 158, 48), bar.x + 14, bar.y + 34)
        else:
            draw_text(screen, "Power used / none", self.small_font,
                      (148, 128, 88), bar.x + 14, bar.y + 34)

    # ── Buttons — action card style ──────────────────────────────────────
    def draw_buttons(self, screen, buttons):
        mouse_pos = pygame.mouse.get_pos()
        icons = ["▲1", "▲2", "▲3", "⇅2", "⇅3", "⚡"]

        for idx, btn in enumerate(buttons):
            rect = btn["rect"]
            color = btn["color"]
            hover = rect.collidepoint(mouse_pos)

            # Shadow
            ss = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
            pygame.draw.rect(ss, (0, 0, 0, 130),
                             (4, 4, rect.width, rect.height), border_radius=10)
            screen.blit(ss, (rect.x - 4, rect.y - 4))

            # Card body
            card_c = tuple(min(255, c + 18) for c in color) if hover else color
            pygame.draw.rect(screen, card_c, rect, border_radius=10)

            # Inner lighter face
            inner = rect.inflate(-5, -5)
            face_c = tuple(min(255, c + 32) for c in color)
            pygame.draw.rect(screen, face_c, inner, border_radius=8)

            # Gloss stripe at top
            gs = pygame.Surface((inner.width - 4, inner.height // 2 - 2), pygame.SRCALPHA)
            gs.fill((255, 255, 255, 48 if hover else 28))
            screen.blit(gs, (inner.x + 2, inner.y + 2))

            # Border
            bc = (255, 244, 208) if hover else tuple(min(255, c + 75) for c in color)
            pygame.draw.rect(screen, bc, rect, 2 if hover else 1, border_radius=10)

            # Icon
            icon = icons[idx] if idx < len(icons) else ""
            if icon:
                ifont = pygame.font.SysFont("arialblack", 13)
                isurf = ifont.render(icon, True, (255, 248, 225))
                screen.blit(isurf, (rect.centerx - isurf.get_width() // 2, rect.y + 5))

            draw_text(screen, btn["text"], self.small_font, (255, 246, 222),
                      rect.centerx, rect.centery + 7, center=True, shadow=True)

    # ── Track ────────────────────────────────────────────────────────────
    def draw_track(self, screen, tokens):
        nodes = self._get_nodes()
        node_r = 22

        # Path connections
        for i in range(len(nodes) - 1):
            x1, y1 = int(nodes[i][0]), int(nodes[i][1])
            x2, y2 = int(nodes[i+1][0]), int(nodes[i+1][1])
            pygame.draw.line(screen, (115, 90, 40), (x1, y1), (x2, y2), 6)
            pygame.draw.line(screen, (152, 122, 58), (x1, y1), (x2, y2), 3)
            pygame.draw.line(screen, (175, 145, 72), (x1, y1), (x2, y2), 1)

        # Stone nodes
        for i, (nx, ny) in enumerate(nodes):
            draw_stone_node(screen, nx, ny, node_r, i,
                            is_finish=(i == TRACK_LENGTH),
                            is_start=(i == 0),
                            tick=self._tick)

        # Tokens on track — small cylinders under their node
        token_slots: dict[int, int] = {}
        for token in tokens:
            pos = min(token.position, len(nodes) - 1)
            slot = token_slots.get(pos, 0)
            nx, ny = nodes[pos]
            col = slot % 3
            row = slot // 3
            tx = nx + (col - 1) * 22
            ty = ny + node_r + 24 + row * 36
            draw_tiki_cylinder(screen, tx, ty, 17, 28,
                               PLAYER_COLORS[token.owner_id % len(PLAYER_COLORS)])
            token_slots[pos] = slot + 1

        draw_text(screen, "🌋  ISLAND  TRAIL", self.label_font, (195, 168, 78),
                  PLAY_X + PLAY_W // 2, PLAY_Y + 13, center=True)

    # ── Stack — totem pole ────────────────────────────────────────────────
    def draw_stack(self, screen, stack):
        if not stack:
            return

        label_y = STACK_Y - len(stack) * STACK_SPACING - 52
        draw_text(screen, "🗿  SACRED TOTEM", self.label_font, (195, 168, 78),
                  STACK_X, label_y, center=True)

        # Stone altar steps
        for step in range(3):
            sw = 78 - step * 13
            sr = pygame.Rect(STACK_X - sw // 2,
                             STACK_Y + TOKEN_RADIUS + step * 9 + 2, sw, 10)
            shade = (48 + step * 11, 58 + step * 13, 38 + step * 9)
            pygame.draw.rect(screen, shade, sr, border_radius=4)
            pygame.draw.rect(screen, (82, 98, 62), sr, 1, border_radius=4)

        # Altar fire ring
        base_y = STACK_Y + TOKEN_RADIUS + 8
        for fi in range(8):
            angle = (fi / 8) * math.pi * 2 + self._tick * 0.035
            fr = 44
            fx = STACK_X + int(math.cos(angle) * fr)
            fy = base_y + int(math.sin(angle) * fr * 0.32)
            fh = int(11 + 5 * math.sin(self._tick * 0.18 + fi * 0.88))
            for fph in range(fh):
                t = fph / fh
                fc = (min(255, 255 - int(t * 52)), min(255, int(162 * (1 - t))), 8)
                pygame.draw.circle(screen, fc, (fx, fy - fph), max(1, int(2.5 - t * 1.5)))
            pygame.draw.circle(screen, (255, 198, 38), (fx, fy), 3)
            pygame.draw.circle(screen, (255, 115, 8), (fx, fy), 2)

        # Tiki cylinder stack — wide, like real game totem pole
        cyl_w = 54
        cyl_h = int(STACK_SPACING * 1.55)

        for i, token in enumerate(reversed(stack)):
            ty = STACK_Y - i * STACK_SPACING
            is_top = (i == len(stack) - 1)
            draw_tiki_cylinder(screen, STACK_X, ty, cyl_w, cyl_h,
                               token.color, highlight=is_top)

        # TOP badge
        top_y = STACK_Y - (len(stack) - 1) * STACK_SPACING - cyl_h // 2 - 22
        bw = 52
        badge = pygame.Rect(STACK_X - bw // 2, top_y, bw, 20)
        pygame.draw.rect(screen, (198, 38, 18), badge, border_radius=10)
        pygame.draw.rect(screen, (255, 178, 48), badge, 2, border_radius=10)
        draw_text(screen, "TOP", self.tiny_font, (255, 238, 188),
                  badge.centerx, badge.centery, center=True)

    # ── Overlay ───────────────────────────────────────────────────────────
    def draw_overlay_message(self, screen, title, subtitle):
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((5, 3, 1, 188))
        screen.blit(ov, (0, 0))

        bw, bh = 540, 228
        box = pygame.Rect(WIDTH // 2 - bw // 2, HEIGHT // 2 - bh // 2, bw, bh)

        ss = pygame.Surface((bw + 14, bh + 14), pygame.SRCALPHA)
        pygame.draw.rect(ss, (0, 0, 0, 175), (7, 7, bw, bh), border_radius=24)
        screen.blit(ss, (box.x - 7, box.y - 7))

        for by in range(box.y, box.bottom, 15):
            idx = (by - box.y) // 15
            pc = (78 + idx % 2 * 9, 50 + idx % 2 * 5, 16 + idx % 2 * 3)
            pr = pygame.Rect(box.x, by, bw, min(15, box.bottom - by))
            pygame.draw.rect(screen, pc, pr)
        pygame.draw.rect(screen, (58, 36, 11), box, border_radius=24)
        pygame.draw.rect(screen, (255, 198, 48), box, 5, border_radius=24)
        pygame.draw.rect(screen, (178, 132, 28), box, 2, border_radius=24)

        stripe = pygame.Rect(box.x + 5, box.y + 5, bw - 10, 8)
        pygame.draw.rect(screen, (255, 198, 48), stripe, border_radius=4)

        draw_text(screen, title, self.big_font, (255, 218, 52),
                  box.centerx, box.centery - 25, center=True, shadow=True)
        draw_text(screen, subtitle, self.small_font, (198, 228, 182),
                  box.centerx, box.centery + 48, center=True)