"""Sistema de partículas para humo, chorro de agua y vapor."""
import math
import random
from dataclasses import dataclass, field
from typing import List, Tuple

import pygame


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: Tuple[int, int, int]
    size: float


@dataclass
class ParticleSystem:
    particles: List[Particle] = field(default_factory=list)
    gravity_mps2: float = 9.81

    def emit_water(self, x: float, y: float, count: int = 8) -> None:
        """Chorro denso de gotas azules hacia abajo."""
        for _ in range(count):
            angle = math.radians(random.uniform(255, 285))
            speed = random.uniform(180, 280)
            self.particles.append(Particle(
                x=x + random.uniform(-3, 3),
                y=y,
                vx=speed * math.cos(angle),
                vy=-speed * math.sin(angle),
                life=random.uniform(0.4, 0.9),
                max_life=0.9,
                color=(80, 160, 240),
                size=random.uniform(2, 4),
            ))

    def emit_vapor(self, x: float, y: float, count: int = 5) -> None:
        """Vapor blanco difuso."""
        for _ in range(count):
            angle = math.radians(random.uniform(240, 300))
            speed = random.uniform(80, 150)
            self.particles.append(Particle(
                x=x + random.uniform(-4, 4),
                y=y,
                vx=speed * math.cos(angle),
                vy=-speed * math.sin(angle),
                life=random.uniform(0.5, 1.0),
                max_life=1.0,
                color=(230, 230, 240),
                size=random.uniform(4, 7),
            ))

    def emit_smoke(self, x: float, y: float, count: int = 2) -> None:
        """Estela residual gris claro."""
        for _ in range(count):
            self.particles.append(Particle(
                x=x + random.uniform(-2, 2),
                y=y + random.uniform(-2, 2),
                vx=random.uniform(-15, 15),
                vy=random.uniform(-30, 0),
                life=random.uniform(0.8, 1.6),
                max_life=1.6,
                color=(200, 200, 210),
                size=random.uniform(3, 6),
            ))

    def update(self, dt: float) -> None:
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy += self.gravity_mps2 * dt * 30  # exagerado para feedback visual
            alive.append(p)
        self.particles = alive

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            alpha = max(0, min(255, int(255 * (p.life / p.max_life))))
            color = (*p.color, alpha)
            size = int(p.size * (p.life / p.max_life) + 1)
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, color, (size, size), size)
            surface.blit(s, (p.x - size, p.y - size))
