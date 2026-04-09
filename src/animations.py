import pygame
import math


class FloatingText:
    def __init__(self, text, x, y, color, size=22):
        self.text = text
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.size   = size
        self.life   = 70
        self.max_life = 70

    def update(self):
        self.y    -= 1.2
        self.life -= 1

    def alive(self):
        return self.life > 0

    def draw(self, screen, font):
        alpha = int(255 * (self.life / self.max_life))
        surf = font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        r = surf.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(surf, r)


class Pulse:
    """A simple pulsing scale value for highlighting active elements."""
    def __init__(self, speed=0.06, lo=0.85, hi=1.0):
        self.t    = 0.0
        self.speed = speed
        self.lo   = lo
        self.hi   = hi

    def update(self):
        self.t += self.speed

    @property
    def value(self):
        return self.lo + (self.hi - self.lo) * (0.5 + 0.5 * math.sin(self.t))


class WaveEffect:
    """Generates a gentle sine-wave offset for decorative elements."""
    def __init__(self, speed=0.03, amplitude=4):
        self.t = 0.0
        self.speed     = speed
        self.amplitude = amplitude

    def update(self):
        self.t += self.speed

    def offset(self, phase=0.0):
        return self.amplitude * math.sin(self.t + phase)


class Particle:
    def __init__(self, x, y, color):
        import random
        self.x  = float(x)
        self.y  = float(y)
        self.color = color
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-3, -0.5)
        self.life     = random.randint(30, 55)
        self.max_life = self.life
        self.radius   = random.randint(3, 7)

    def update(self):
        self.x   += self.vx
        self.y   += self.vy
        self.vy  += 0.08
        self.life -= 1

    def alive(self):
        return self.life > 0

    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha),
                           (self.radius, self.radius), self.radius)
        screen.blit(surf, (int(self.x) - self.radius, int(self.y) - self.radius))