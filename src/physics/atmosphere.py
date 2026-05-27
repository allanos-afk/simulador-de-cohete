"""Modelo de atmósfera estándar internacional (ISA), troposfera.

Calcula temperatura, presión y densidad del aire en función de la altura
sobre el nivel del mar. Válido hasta ~11 km (suficiente para cohetes de agua).
"""
import math

from src.utils.constants import G0, R_AIR, P_SL, T_SL, LAPSE_RATE


def temperature(altitude_m: float) -> float:
    """Temperatura del aire (K) a la altura dada."""
    return max(T_SL - LAPSE_RATE * altitude_m, 216.65)  # límite troposfera


def pressure(altitude_m: float) -> float:
    """Presión atmosférica (Pa) a la altura dada."""
    T = temperature(altitude_m)
    if altitude_m < 11_000:
        exponent = G0 / (R_AIR * LAPSE_RATE)
        return P_SL * (T / T_SL) ** exponent
    # Estratosfera baja (isoterma) — fallback
    P11 = P_SL * (216.65 / T_SL) ** (G0 / (R_AIR * LAPSE_RATE))
    return P11 * math.exp(-G0 * (altitude_m - 11_000) / (R_AIR * 216.65))


def density(altitude_m: float) -> float:
    """Densidad del aire (kg/m³)."""
    return pressure(altitude_m) / (R_AIR * temperature(altitude_m))


def gravity(altitude_m: float) -> float:
    """Aceleración gravitatoria (m/s²) variable con altura."""
    from src.utils.constants import EARTH_RADIUS
    return G0 * (EARTH_RADIUS / (EARTH_RADIUS + altitude_m)) ** 2
