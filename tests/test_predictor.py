"""Tests del predictor analítico vs simulación numérica."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.default_config import DEFAULT_ROCKET, DEFAULT_SIM
from src.simulation.predictor import predict_max_altitude
from src.simulation.simulator import Simulator


def test_higher_pressure_gives_higher_prediction():
    a = predict_max_altitude(45.0, DEFAULT_ROCKET)
    b = predict_max_altitude(90.0, DEFAULT_ROCKET)
    c = predict_max_altitude(135.0, DEFAULT_ROCKET)
    assert a < b < c


def test_zero_or_atmospheric_pressure_gives_zero():
    # 1 atm ≈ 14.7 psi
    assert predict_max_altitude(14.0, DEFAULT_ROCKET) == 0.0
    assert predict_max_altitude(5.0, DEFAULT_ROCKET) == 0.0


def test_predictor_within_order_of_simulation():
    """El predictor debe estar dentro de 50% de la simulación numérica."""
    pressure = 90.0  # psi
    pred = predict_max_altitude(pressure, DEFAULT_ROCKET)
    sim = Simulator(DEFAULT_ROCKET, DEFAULT_SIM, pressure)
    traj = sim.run()
    real = traj.max_altitude
    assert real > 0
    rel = abs(real - pred) / real
    assert rel < 0.5, f"error relativo {rel*100:.1f}% (pred={pred:.1f}, real={real:.1f})"


if __name__ == "__main__":
    test_higher_pressure_gives_higher_prediction()
    test_zero_or_atmospheric_pressure_gives_zero()
    test_predictor_within_order_of_simulation()
    print("predictor tests OK")
