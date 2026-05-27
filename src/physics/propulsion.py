"""Modelo de propulsión del cohete de agua/aire comprimido.

Tres fases:
  1) Agua: el aire comprimido expulsa agua por la tobera. Expansión adiabática del aire.
  2) Aire: agotada el agua, el aire se descarga por la tobera (descarga compresible).
  3) Balístico: presión interna = presión atmosférica, sin empuje.
"""
import math

from config.default_config import RocketConfig
from src.physics import atmosphere
from src.physics.rocket import RocketState
from src.utils.constants import GAMMA_AIR, R_AIR, WATER_DENSITY, T_SL


def _exit_velocity_water(p_internal: float, p_external: float) -> float:
    """Velocidad de salida del agua por Bernoulli incompresible.

    v_e = √(2·ΔP/ρ_agua)
    """
    dp = max(p_internal - p_external, 0.0)
    return math.sqrt(2.0 * dp / WATER_DENSITY)


def update_propulsion(state: RocketState, rocket: RocketConfig, dt: float) -> None:
    """Avanza el estado del cohete un paso de tiempo dt aplicando la propulsión.

    Modifica el estado en sitio: actualiza presión, volumen de aire, masa de agua,
    empuje y fase del vuelo.
    """
    p_atm = atmosphere.pressure(state.altitude_m)

    # ---- FASE 1: agua ----
    if state.water_mass_kg > 1e-6 and state.pressure_pa > p_atm:
        v_e = _exit_velocity_water(state.pressure_pa, p_atm)
        # Caudal másico de agua: ṁ = ρ·A·v_e
        m_dot = WATER_DENSITY * rocket.nozzle_area_m2 * v_e
        # Empuje: F = ṁ·v_e + (P_internal - P_atm)·A_tobera
        # Para cohetes de agua, el término de presión es pequeño; mantenemos ambos.
        thrust = m_dot * v_e + (state.pressure_pa - p_atm) * rocket.nozzle_area_m2

        # Volumen de agua que sale en dt
        dV_water = (m_dot / WATER_DENSITY) * dt
        water_removed_kg = m_dot * dt
        if water_removed_kg > state.water_mass_kg:
            # Ajustar dt efectivo si se acaba el agua dentro del paso
            water_removed_kg = state.water_mass_kg
            dV_water = water_removed_kg / WATER_DENSITY

        # Expansión adiabática del aire: P·V^γ = constante
        # Nuevo volumen de aire = volumen anterior + agua expulsada
        new_air_volume = state.air_volume_m3 + dV_water
        new_pressure = state.pressure_pa * (state.air_volume_m3 / new_air_volume) ** GAMMA_AIR

        state.air_volume_m3 = new_air_volume
        state.pressure_pa = new_pressure
        state.water_mass_kg -= water_removed_kg
        state.thrust_n = thrust
        state.phase = "water"
        return

    # ---- FASE 2: aire ----
    if state.pressure_pa > p_atm * 1.02:
        # Descarga adiabática de gas. Aproximación de flujo isentrópico
        # con flujo choked si P_int/P_atm > ((γ+1)/2)^(γ/(γ-1)) ≈ 1.893
        gamma = GAMMA_AIR
        critical_ratio = ((gamma + 1) / 2) ** (gamma / (gamma - 1))

        # Densidad del aire dentro del tanque, asumiendo expansión adiabática desde T_SL
        # T_interno aproximado por relación adiabática
        T_internal = T_SL * (state.pressure_pa / 101325.0) ** ((gamma - 1) / gamma)
        rho_internal = state.pressure_pa / (R_AIR * T_internal)

        if state.pressure_pa / p_atm >= critical_ratio:
            # Flujo choked: velocidad sónica en garganta
            v_e = math.sqrt(gamma * R_AIR * T_internal * (2 / (gamma + 1)))
            rho_throat = rho_internal * (2 / (gamma + 1)) ** (1 / (gamma - 1))
        else:
            # Flujo subsónico
            pr = p_atm / state.pressure_pa
            v_e = math.sqrt(
                2 * gamma / (gamma - 1) * R_AIR * T_internal * (1 - pr ** ((gamma - 1) / gamma))
            )
            rho_throat = rho_internal * pr ** (1 / gamma)

        m_dot_air = rho_throat * rocket.nozzle_area_m2 * v_e
        thrust = m_dot_air * v_e + (state.pressure_pa - p_atm) * rocket.nozzle_area_m2

        # Masa de aire dentro del tanque
        air_mass = rho_internal * state.air_volume_m3
        mass_out = m_dot_air * dt
        if mass_out > air_mass * 0.5:
            mass_out = air_mass * 0.5  # estabilidad numérica

        # Nueva presión por expansión adiabática del aire restante
        new_air_mass = air_mass - mass_out
        new_rho = new_air_mass / state.air_volume_m3
        # P ∝ ρ^γ (adiabática)
        state.pressure_pa = state.pressure_pa * (new_rho / rho_internal) ** gamma
        state.thrust_n = max(thrust, 0.0)
        state.phase = "air"
        return

    # ---- FASE 3: balístico ----
    state.thrust_n = 0.0
    state.pressure_pa = p_atm
    state.phase = "ballistic"
