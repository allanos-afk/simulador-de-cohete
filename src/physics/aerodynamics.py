"""Cálculo de fuerza de arrastre aerodinámico en 2D.

El arrastre apunta siempre en sentido opuesto al vector velocidad.
F_d = ½ · ρ · v² · CdA, descompuesta sobre los ejes según el unitario de v.
"""
import math

from src.physics import atmosphere


def drag_force_2d(vx_ms: float, vy_ms: float, altitude_m: float,
                  cd_times_area: float) -> tuple[float, float]:
    """Devuelve (Fx, Fy) — arrastre opuesto al vector velocidad.

    cd_times_area es el producto efectivo Cd · A (combina cuerpo y paracaídas
    si éste está desplegado).
    """
    speed = math.hypot(vx_ms, vy_ms)
    if speed < 1e-9:
        return 0.0, 0.0
    rho = atmosphere.density(altitude_m)
    magnitude = 0.5 * rho * speed * speed * cd_times_area
    ux = vx_ms / speed
    uy = vy_ms / speed
    return -magnitude * ux, -magnitude * uy


# Mantener firma 1D para tests existentes
def drag_force(velocity_ms: float, altitude_m: float,
               drag_coefficient: float, frontal_area_m2: float) -> float:
    """Drag vertical (1D, para tests). Signo opuesto a la velocidad."""
    rho = atmosphere.density(altitude_m)
    return -0.5 * rho * velocity_ms * abs(velocity_ms) * drag_coefficient * frontal_area_m2
