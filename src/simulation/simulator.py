"""Orquestador principal de la simulación 2D.

Combina propulsión, aerodinámica vectorial, atmósfera y paracaídas.
Avanza el estado paso a paso con RK4 sobre el estado 4D (x, y, vx, vy).
"""
import math

from config.default_config import RocketConfig, SimulationConfig
from src.physics import aerodynamics, atmosphere, propulsion
from src.physics.integrator import rk4_step_2d
from src.physics.rocket import RocketState
from src.simulation.trajectory import Trajectory, TrajectoryPoint


class Simulator:
    def __init__(
        self,
        rocket: RocketConfig,
        sim_config: SimulationConfig,
        initial_pressure_psi: float,
        wind_mps: float = 0.0,
    ):
        self.rocket = rocket
        self.config = sim_config
        self.wind_mps = wind_mps    # horizontal, +x
        self.state = RocketState.initial(rocket, initial_pressure_psi)
        self.trajectory = Trajectory()

        # Dirección de lanzamiento (inicial del eje del cohete)
        angle_rad = math.radians(sim_config.launch_angle_deg)
        self._launch_dir_x = math.cos(angle_rad)
        self._launch_dir_y = math.sin(angle_rad)

        self._record()
        self._finished = False

    @property
    def finished(self) -> bool:
        return self._finished

    # ------------------------------------------------------------------
    def _effective_cd_area(self) -> float:
        """Cd·A efectivo del cohete (incluye paracaídas si está desplegado)."""
        base = self.rocket.drag_coefficient * self.rocket.frontal_area_m2
        if not self.state.parachute_deployed:
            return base
        # Apertura gradual del paracaídas (drag escala con apertura²)
        f = self.state.parachute_open_fraction
        chute = (self.rocket.parachute_drag_coefficient
                 * self.rocket.parachute_area_m2 * (f ** 2))
        return base + chute

    def _rocket_axis(self, vx: float, vy: float) -> tuple[float, float]:
        """Vector unitario del eje del cohete (apuntando hacia donde mira la ojiva).

        Reglas:
          - Con paracaídas desplegado: vertical (cae parada).
          - Mientras la velocidad SOBRE EL SUELO es baja (rocket aún guiado por el
            lanzador, aletas sin efecto): dirección de lanzamiento fija.
          - Cuando hay flujo aerodinámico real: se alinea con la velocidad
            RELATIVA al aire → weathercocking visible.
        """
        if self.state.parachute_deployed:
            return 0.0, 1.0
        ground_speed = math.hypot(vx, vy)
        if ground_speed < 5.0:
            return self._launch_dir_x, self._launch_dir_y
        rvx = vx - self.wind_mps
        rvy = vy
        rspeed = math.hypot(rvx, rvy)
        if rspeed < 1e-3:
            return self._launch_dir_x, self._launch_dir_y
        return rvx / rspeed, rvy / rspeed

    def _accel(self, x: float, y: float, vx: float, vy: float) -> tuple[float, float]:
        mass = self.state.total_mass(self.rocket)
        thrust = self.state.thrust_n

        # Empuje a lo largo del eje del cohete (weathercocking)
        ax_dir, ay_dir = self._rocket_axis(vx, vy)
        tx = thrust * ax_dir
        ty = thrust * ay_dir

        # Drag opuesto a la velocidad RELATIVA al aire
        rvx = vx - self.wind_mps
        rvy = vy
        dx, dy = aerodynamics.drag_force_2d(rvx, rvy, y, self._effective_cd_area())

        g = atmosphere.gravity(y)
        ax = (tx + dx) / mass
        ay = (ty + dy) / mass - g
        return ax, ay

    # ------------------------------------------------------------------
    def step(self, dt: float | None = None) -> None:
        if self._finished:
            return
        dt = dt if dt is not None else self.config.dt_physics_s

        # 1) Propulsión (modifica presión, masa de agua, empuje, fase)
        propulsion.update_propulsion(self.state, self.rocket, dt)

        # 2) Detectar apogeo y activar paracaídas
        if not self.state.apogee_reached and self.state.phase == "ballistic" and self.state.vy_ms <= 0.0:
            self.state.apogee_reached = True
            self.state.time_at_apogee_s = self.state.time_s

        if self.state.apogee_reached and not self.state.parachute_deployed:
            if (self.state.time_s - self.state.time_at_apogee_s) >= self.rocket.parachute_deploy_delay_s:
                self.state.parachute_deployed = True

        if self.state.parachute_deployed and self.state.parachute_open_fraction < 1.0:
            self.state.parachute_open_fraction = min(
                1.0,
                self.state.parachute_open_fraction + dt / self.rocket.parachute_open_time_s,
            )

        # 3) Drag para registro/HUD (usando velocidad relativa al aire)
        dx, dy = aerodynamics.drag_force_2d(
            self.state.vx_ms - self.wind_mps, self.state.vy_ms,
            self.state.altitude_m, self._effective_cd_area(),
        )
        self.state.drag_n = math.hypot(dx, dy)

        # 4) Integrar cinemática 2D con RK4
        new_x, new_y, new_vx, new_vy = rk4_step_2d(
            self.state.x_m, self.state.altitude_m,
            self.state.vx_ms, self.state.vy_ms,
            dt, self._accel,
        )

        # 5) Aterrizaje
        if new_y <= self.config.ground_level_m and new_vy < 0:
            new_y = self.config.ground_level_m
            new_vx = 0.0
            new_vy = 0.0
            self._finished = True

        self.state.x_m = new_x
        self.state.altitude_m = new_y
        self.state.vx_ms = new_vx
        self.state.vy_ms = new_vy
        self.state.mass_kg = self.state.total_mass(self.rocket)
        self.state.time_s += dt

        self._record()

        if self.state.time_s > self.config.max_sim_time_s:
            self._finished = True

    def run(self) -> Trajectory:
        while not self._finished:
            self.step()
        return self.trajectory

    def _record(self) -> None:
        self.trajectory.append(TrajectoryPoint(
            t=self.state.time_s,
            x=self.state.x_m,
            y=self.state.altitude_m,
            vx=self.state.vx_ms,
            vy=self.state.vy_ms,
            mass=self.state.total_mass(self.rocket),
            thrust=self.state.thrust_n,
            drag=self.state.drag_n,
            pressure=self.state.pressure_pa,
            phase=self.state.phase,
            parachute=self.state.parachute_deployed,
        ))
