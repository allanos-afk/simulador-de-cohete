"""Test del integrador RK4 con caída libre sin drag."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.physics.integrator import rk4_step


def test_free_fall_from_100m():
    g = 9.81
    y, v = 100.0, 0.0
    dt = 0.001
    t = 0.0
    while y > 0:
        y, v = rk4_step(y, v, dt, lambda yy, vv: -g)
        t += dt
    # Esperado: t = sqrt(2h/g) ≈ 4.515 s
    assert abs(t - 4.515) < 0.02


def test_constant_velocity_no_accel():
    y, v = 0.0, 5.0
    new_y, new_v = rk4_step(y, v, 1.0, lambda yy, vv: 0.0)
    assert abs(new_y - 5.0) < 1e-9
    assert abs(new_v - 5.0) < 1e-9


if __name__ == "__main__":
    test_free_fall_from_100m()
    test_constant_velocity_no_accel()
    print("integrator tests OK")
