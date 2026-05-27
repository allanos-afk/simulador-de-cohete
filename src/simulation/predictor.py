"""Predicción analítica (cerrada) de altura máxima.

No usa ML. Es una aproximación física basada en:
  - Bernoulli para velocidad de salida del agua.
  - Ecuación de Tsiolkovsky modificada para Δv tras quemado.
  - Balística con drag promediado para altura tras burnout.

Útil para mostrar "altura esperada" en la pantalla de entrada antes de lanzar.
"""
import math

from config.default_config import RocketConfig
from src.utils.constants import G0, WATER_DENSITY, AIR_DENSITY_SL, P_SL
from src.utils.units import psi_to_pa


def predict_max_altitude(pressure_psi: float, rocket: RocketConfig) -> float:
    """Devuelve la altura máxima predicha (m) para la presión inicial dada (psi)."""
    p0 = psi_to_pa(pressure_psi)
    if p0 <= P_SL:
        return 0.0

    # --- Fase de empuje de agua ---
    # Velocidad de salida promedio (presión cae durante el quemado).
    # Usamos un promedio geométrico para considerar la caída adiabática.
    v_initial = math.sqrt(2.0 * (p0 - P_SL) / WATER_DENSITY)

    # Presión al final del agua (expansión adiabática)
    V_air_0 = rocket.air_volume_initial_m3
    V_air_end = rocket.tank_volume_m3
    p_end = p0 * (V_air_0 / V_air_end) ** 1.4
    v_final = math.sqrt(2.0 * max(p_end - P_SL, 0.0) / WATER_DENSITY)

    v_e_avg = (v_initial + v_final) / 2.0

    # Masas
    water_mass = rocket.water_volume_m3 * WATER_DENSITY
    m0 = rocket.dry_mass_kg + water_mass
    m_f = rocket.dry_mass_kg

    if m_f <= 0:
        return 0.0

    # Tiempo de quemado (caudal medio)
    m_dot_avg = WATER_DENSITY * rocket.nozzle_area_m2 * v_e_avg
    if m_dot_avg <= 0:
        return 0.0
    t_burn = water_mass / m_dot_avg

    # Δv ideal de Tsiolkovsky menos pérdida por gravedad durante el quemado
    delta_v = v_e_avg * math.log(m0 / m_f) - G0 * t_burn

    if delta_v <= 0:
        return 0.0

    # Altura ganada durante el quemado (aceleración media)
    h_burn = 0.5 * delta_v * t_burn

    # --- Fase balística con drag promediado ---
    # h_balístico = (1/(2k)) · ln(1 + k·v²/g),  k = ρ·Cd·A / (2·m_f)
    rho_avg = AIR_DENSITY_SL * 0.95  # ligero ajuste por altura promedio
    k = rho_avg * rocket.drag_coefficient * rocket.frontal_area_m2 / (2.0 * m_f)
    if k > 0:
        h_ballistic = (1.0 / (2.0 * k)) * math.log(1.0 + k * delta_v ** 2 / G0)
    else:
        h_ballistic = delta_v ** 2 / (2.0 * G0)

    return max(h_burn + h_ballistic, 0.0)
