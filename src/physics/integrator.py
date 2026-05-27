"""Integradores RK4."""
from typing import Callable, Tuple


def rk4_step(
    y: float,
    v: float,
    dt: float,
    accel_fn: Callable[[float, float], float],
) -> Tuple[float, float]:
    """RK4 1D — usado en tests heredados."""
    k1y = v
    k1v = accel_fn(y, v)

    k2y = v + 0.5 * dt * k1v
    k2v = accel_fn(y + 0.5 * dt * k1y, v + 0.5 * dt * k1v)

    k3y = v + 0.5 * dt * k2v
    k3v = accel_fn(y + 0.5 * dt * k2y, v + 0.5 * dt * k2v)

    k4y = v + dt * k3v
    k4v = accel_fn(y + dt * k3y, v + dt * k3v)

    new_y = y + (dt / 6.0) * (k1y + 2 * k2y + 2 * k3y + k4y)
    new_v = v + (dt / 6.0) * (k1v + 2 * k2v + 2 * k3v + k4v)
    return new_y, new_v


def rk4_step_2d(
    x: float, y: float, vx: float, vy: float, dt: float,
    accel_fn: Callable[[float, float, float, float], Tuple[float, float]],
) -> Tuple[float, float, float, float]:
    """RK4 sobre el estado (x, y, vx, vy).

    accel_fn(x, y, vx, vy) -> (ax, ay)
    """
    ax1, ay1 = accel_fn(x, y, vx, vy)
    k1x, k1y = vx, vy
    k1vx, k1vy = ax1, ay1

    ax2, ay2 = accel_fn(
        x + 0.5 * dt * k1x, y + 0.5 * dt * k1y,
        vx + 0.5 * dt * k1vx, vy + 0.5 * dt * k1vy,
    )
    k2x = vx + 0.5 * dt * k1vx
    k2y = vy + 0.5 * dt * k1vy
    k2vx, k2vy = ax2, ay2

    ax3, ay3 = accel_fn(
        x + 0.5 * dt * k2x, y + 0.5 * dt * k2y,
        vx + 0.5 * dt * k2vx, vy + 0.5 * dt * k2vy,
    )
    k3x = vx + 0.5 * dt * k2vx
    k3y = vy + 0.5 * dt * k2vy
    k3vx, k3vy = ax3, ay3

    ax4, ay4 = accel_fn(
        x + dt * k3x, y + dt * k3y,
        vx + dt * k3vx, vy + dt * k3vy,
    )
    k4x = vx + dt * k3vx
    k4y = vy + dt * k3vy
    k4vx, k4vy = ax4, ay4

    new_x = x + (dt / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)
    new_y = y + (dt / 6.0) * (k1y + 2 * k2y + 2 * k3y + k4y)
    new_vx = vx + (dt / 6.0) * (k1vx + 2 * k2vx + 2 * k3vx + k4vx)
    new_vy = vy + (dt / 6.0) * (k1vy + 2 * k2vy + 2 * k3vy + k4vy)
    return new_x, new_y, new_vx, new_vy
