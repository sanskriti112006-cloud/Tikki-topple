import pygame

def draw_text(surface, text, font, color, x, y, center=False, shadow=False):
    if shadow:
        shadow_surf = font.render(text, True, (0, 0, 0))
        sr = shadow_surf.get_rect()
        if center:
            sr.center = (x + 2, y + 2)
        else:
            sr.topleft = (x + 2, y + 2)
        surface.blit(shadow_surf, sr)

    txt = font.render(text, True, color)
    rect = txt.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(txt, rect)


def rounded_rect(surface, color, rect, radius=14, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)


def shadow_rect(surface, rect, shadow_color=(0, 0, 0), offset=5, radius=14, alpha=180):
    shadow_surf = pygame.Surface((rect.width + offset, rect.height + offset), pygame.SRCALPHA)
    sr = pygame.Rect(offset, offset, rect.width, rect.height)
    pygame.draw.rect(shadow_surf, (*shadow_color, alpha), sr, border_radius=radius)
    surface.blit(shadow_surf, (rect.x, rect.y))


def draw_pill(surface, color, rect, border_color=None, border_width=2):
    radius = rect.height // 2
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border_color:
        pygame.draw.rect(surface, border_color, rect, border_width, border_radius=radius)


def draw_glow_circle(surface, color, center, radius, glow_radius=8):
    # soft outer glow using alpha surface
    glow_surf = pygame.Surface((radius * 2 + glow_radius * 4,
                                radius * 2 + glow_radius * 4), pygame.SRCALPHA)
    cx = glow_surf.get_width() // 2
    cy = glow_surf.get_height() // 2
    for r in range(glow_radius, 0, -1):
        alpha = int(60 * (r / glow_radius))
        pygame.draw.circle(glow_surf, (*color, alpha), (cx, cy), radius + r)
    surface.blit(glow_surf, (center[0] - cx, center[1] - cy))
    pygame.draw.circle(surface, color, center, radius)


def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def clamp(val, lo, hi):
    return max(lo, min(hi, val))