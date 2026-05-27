"""Parámetros físicos y configuración por defecto del cohete y simulación.

Solo se modifica la presión desde la UI. Todo lo demás vive aquí
para mantener la simulación reproducible y la UI limpia.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class RocketConfig:
    # Geometría (botella de gaseosa de 2 L)
    body_diameter_m: float = 0.10          # 10 cm
    body_length_m: float = 0.32            # 32 cm
    nozzle_diameter_m: float = 0.022       # 22 mm (cuello de botella estándar)
    fin_count: int = 4

    # Masas
    dry_mass_kg: float = 0.150             # 150 g

    # Tanque y propelente
    tank_volume_m3: float = 0.002          # 2 litros
    water_fill_fraction: float = 0.33      # 1/3 del tanque con agua

    # Aerodinámica del cuerpo
    drag_coefficient: float = 0.45         # Cd típico botella con aletas

    # Paracaídas
    parachute_diameter_m: float = 0.95     # 95 cm de diámetro
    parachute_drag_coefficient: float = 1.4
    parachute_deploy_delay_s: float = 0.25 # Retardo tras apogeo antes de abrir
    parachute_open_time_s: float = 0.35    # Tiempo de apertura progresiva

    @property
    def frontal_area_m2(self) -> float:
        return math.pi * (self.body_diameter_m / 2) ** 2

    @property
    def nozzle_area_m2(self) -> float:
        return math.pi * (self.nozzle_diameter_m / 2) ** 2

    @property
    def water_volume_m3(self) -> float:
        return self.tank_volume_m3 * self.water_fill_fraction

    @property
    def air_volume_initial_m3(self) -> float:
        return self.tank_volume_m3 * (1.0 - self.water_fill_fraction)

    @property
    def parachute_area_m2(self) -> float:
        return math.pi * (self.parachute_diameter_m / 2) ** 2


@dataclass(frozen=True)
class SimulationConfig:
    dt_physics_s: float = 0.001            # Paso de integración 1 ms
    max_sim_time_s: float = 90.0
    ground_level_m: float = 0.0
    launch_angle_deg: float = 85.0         # Leve inclinación — trayectoria parabólica


@dataclass(frozen=True)
class UIConfig:
    window_width: int = 1280
    window_height: int = 800
    fps: int = 60
    bg_color_top: tuple = (10, 20, 50)
    bg_color_bottom: tuple = (140, 200, 255)
    ground_color: tuple = (70, 100, 50)
    panel_color: tuple = (20, 25, 40)
    accent_color: tuple = (255, 180, 60)
    text_color: tuple = (240, 240, 240)
    # Identidad institucional UNIMAYOR — Colegio Mayor del Cauca
    brand_blue: tuple = (15, 55, 130)
    brand_blue_dark: tuple = (8, 30, 80)
    brand_yellow: tuple = (255, 205, 30)
    brand_yellow_dark: tuple = (200, 150, 10)
    institution_name: str = "Institución Universitaria Colegio Mayor del Cauca"
    institution_short: str = "UNIMAYOR"
    # Rango de presión del slider (psi)
    # 15 psi ≈ 1 bar, 150 psi ≈ 10.3 bar — rango típico de cohetes de agua
    pressure_min_psi: float = 15.0
    pressure_max_psi: float = 150.0
    pressure_default_psi: float = 90.0

    # Rango del viento (m/s) — positivo = sopla hacia la derecha (+x)
    wind_min_mps: float = -10.0
    wind_max_mps: float = 10.0
    wind_default_mps: float = 0.0


DEFAULT_ROCKET = RocketConfig()
DEFAULT_SIM = SimulationConfig()
DEFAULT_UI = UIConfig()
