"""Estado interno del cohete durante la simulación 2D.

Contiene los grados de libertad cinemáticos (posición y velocidad en 2D),
los termodinámicos del tanque y el estado del paracaídas.
"""
from dataclasses import dataclass
import math

from config.default_config import RocketConfig
from src.utils.constants import WATER_DENSITY
from src.utils.units import psi_to_pa


@dataclass
class RocketState:
    # Cinemática 2D — el origen del mundo está en la base del lanzador.
    x_m: float = 0.0
    altitude_m: float = 0.0            # y
    vx_ms: float = 0.0
    vy_ms: float = 0.0
    # Tanque
    pressure_pa: float = 0.0
    air_volume_m3: float = 0.0
    water_mass_kg: float = 0.0
    # Paracaídas
    apogee_reached: bool = False
    time_at_apogee_s: float = 0.0
    parachute_deployed: bool = False
    parachute_open_fraction: float = 0.0   # 0 = cerrado, 1 = totalmente abierto
    # Diagnóstico
    thrust_n: float = 0.0
    drag_n: float = 0.0
    mass_kg: float = 0.0
    phase: str = "init"                # 'water' | 'air' | 'ballistic'
    time_s: float = 0.0

    @classmethod
    def initial(cls, rocket: RocketConfig, initial_pressure_psi: float,
                launch_angle_deg: float = 90.0) -> "RocketState":
        water_mass = rocket.water_volume_m3 * WATER_DENSITY
        return cls(
            x_m=0.0,
            altitude_m=0.0,
            vx_ms=0.0,
            vy_ms=0.0,
            pressure_pa=psi_to_pa(initial_pressure_psi),
            air_volume_m3=rocket.air_volume_initial_m3,
            water_mass_kg=water_mass,
            mass_kg=rocket.dry_mass_kg + water_mass,
            phase="water",
            time_s=0.0,
        )

    def total_mass(self, rocket: RocketConfig) -> float:
        return rocket.dry_mass_kg + self.water_mass_kg

    @property
    def speed_ms(self) -> float:
        return math.hypot(self.vx_ms, self.vy_ms)

    # Compatibilidad con código que usaba velocity_ms (componente vertical)
    @property
    def velocity_ms(self) -> float:
        return self.vy_ms
