"""Tests del modelo ISA."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.physics import atmosphere


def test_sea_level_density():
    assert abs(atmosphere.density(0.0) - 1.225) < 0.01


def test_sea_level_pressure():
    assert abs(atmosphere.pressure(0.0) - 101_325) < 10


def test_density_decreases_with_altitude():
    assert atmosphere.density(0) > atmosphere.density(1_000) > atmosphere.density(5_000)


def test_gravity_decreases_with_altitude():
    assert atmosphere.gravity(0) > atmosphere.gravity(10_000)
    assert abs(atmosphere.gravity(0) - 9.80665) < 1e-6


if __name__ == "__main__":
    test_sea_level_density()
    test_sea_level_pressure()
    test_density_decreases_with_altitude()
    test_gravity_decreases_with_altitude()
    print("atmosphere tests OK")
