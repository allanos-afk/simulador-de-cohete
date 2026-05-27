"""Tests del modelo de propulsión."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.default_config import DEFAULT_ROCKET
from src.physics import propulsion
from src.physics.rocket import RocketState
from src.utils.constants import WATER_DENSITY, P_SL
from src.utils.units import psi_to_pa


def test_exit_velocity_at_72psi():
    # v = sqrt(2·ΔP/ρ) con ΔP = 72.5 psi (≈5 bar) - 1 atm
    p = psi_to_pa(72.5)
    expected = math.sqrt(2.0 * (p - P_SL) / WATER_DENSITY)
    actual = propulsion._exit_velocity_water(p, P_SL)
    assert abs(actual - expected) < 1e-6


def test_phase_progression():
    """Con presión razonable, el cohete debe pasar por las 3 fases."""
    state = RocketState.initial(DEFAULT_ROCKET, initial_pressure_psi=90.0)
    assert state.water_mass_kg > 0

    # Tras suficientes pasos, debe agotarse el agua
    for _ in range(2000):
        propulsion.update_propulsion(state, DEFAULT_ROCKET, dt=0.001)
        if state.phase == "ballistic":
            break
    assert state.phase in ("air", "ballistic")


def test_no_thrust_below_atmospheric():
    state = RocketState.initial(DEFAULT_ROCKET, initial_pressure_psi=7.0)
    state.water_mass_kg = 0.0  # sin agua
    state.pressure_pa = P_SL * 0.9  # debajo de la atmosférica
    propulsion.update_propulsion(state, DEFAULT_ROCKET, dt=0.001)
    assert state.thrust_n == 0.0
    assert state.phase == "ballistic"


if __name__ == "__main__":
    test_exit_velocity_at_72psi()
    test_phase_progression()
    test_no_thrust_below_atmospheric()
    print("propulsion tests OK")
