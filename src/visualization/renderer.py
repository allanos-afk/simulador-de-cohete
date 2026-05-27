"""Renderizador principal: cohete-botella, partículas, paracaídas, HUD y resultados.

Acopla la simulación 2D con la animación. La simulación corre con dt = 1 ms;
varios sub-pasos por frame según una escala de tiempo adaptativa.
"""
import math
import pygame

from config.default_config import RocketConfig, SimulationConfig, UIConfig
from src.simulation.simulator import Simulator
from src.simulation.predictor import predict_max_altitude
from src.visualization import sprites
from src.visualization.camera import Camera
from src.visualization.hud import HUD
from src.visualization.particles import ParticleSystem


class SimulationRenderer:
    def __init__(self, screen: pygame.Surface, ui: UIConfig,
                 rocket: RocketConfig, sim_cfg: SimulationConfig,
                 pressure_psi: float, wind_mps: float = 0.0):
        self.screen = screen
        self.ui = ui
        self.rocket = rocket
        self.sim_cfg = sim_cfg
        self.pressure_psi = pressure_psi
        self.wind_mps = wind_mps

        self.simulator = Simulator(rocket, sim_cfg, pressure_psi, wind_mps=wind_mps)
        self.predicted_altitude = predict_max_altitude(pressure_psi, rocket)

        # Streaks de viento (rayitas que se mueven horizontalmente)
        import random as _rnd
        self._wind_streaks: list[list[float]] = []
        for _ in range(40):
            self._wind_streaks.append([
                _rnd.uniform(0, ui.window_width),
                _rnd.uniform(0, ui.window_height - 80),
                _rnd.uniform(8, 22),
            ])
        self.camera = Camera(ui.window_width, ui.window_height)
        self.particles = ParticleSystem()
        self.hud = HUD((ui.window_width, ui.window_height))

        self.trail: list[tuple[int, int]] = []
        self.max_altitude_seen = 1.0
        self.max_abs_x_seen = 1.0
        self.show_results = False

        # Vista inicial — anticipa el rango total esperado
        anticipated_range = self.predicted_altitude * 0.5
        self.camera.follow(0.0, 0.0, self.predicted_altitude * 1.1, anticipated_range)

        self.substeps_per_frame = max(int((1.0 / ui.fps) / sim_cfg.dt_physics_s), 1)

        self.font_big = pygame.font.SysFont("Arial", 40, bold=True)
        self.font_mid = pygame.font.SysFont("Arial", 22)
        self.font_small = pygame.font.SysFont("Arial", 16)

    # ------------------------------------------------------------------
    def _time_scale(self) -> float:
        """Velocidad de simulación según la fase del vuelo."""
        st = self.simulator.state
        if st.phase in ("water", "air"):
            return 1.0
        if not st.apogee_reached:
            return 2.0
        if st.parachute_deployed:
            return 3.0       # con paracaídas, baja despacio — aceleramos un poco más
        return 4.0

    def update(self, dt_frame: float) -> None:
        if self.show_results:
            return

        substeps = max(int(self.substeps_per_frame * self._time_scale()), 1)
        for _ in range(substeps):
            if self.simulator.finished:
                break
            self.simulator.step()

        state = self.simulator.state
        self.max_altitude_seen = max(self.max_altitude_seen, state.altitude_m)
        self.max_abs_x_seen = max(self.max_abs_x_seen, abs(state.x_m))
        self.camera.follow(
            state.x_m, state.altitude_m,
            max(self.max_altitude_seen, self.predicted_altitude),
            self.max_abs_x_seen,
        )

        # Posición pantalla del cohete
        cx_px, cy_px = self.camera.world_to_screen(state.x_m, state.altitude_m)

        # Ángulo visual del cohete:
        #  - Con paracaídas: vertical (cae parada)
        #  - En subida con empuje: ángulo de lanzamiento
        #  - Sin empuje / caída sin chute: alineado con la velocidad
        angle_deg = self._compute_visual_angle()

        # Emisión de partículas según fase
        rocket_h_px = self.camera.meters_to_px(self.rocket.body_length_m) + 16
        # Tobera (extremo inferior) — descender con ángulo
        rad = math.radians(angle_deg)
        nozzle_offset = rocket_h_px // 2 + 4
        nozzle_x = cx_px + int(nozzle_offset * math.sin(rad))
        nozzle_y = cy_px + int(nozzle_offset * math.cos(rad))

        if state.phase == "water":
            self.particles.emit_water(nozzle_x, nozzle_y, count=6)
        elif state.phase == "air":
            self.particles.emit_vapor(nozzle_x, nozzle_y, count=4)
        else:
            if state.speed_ms > 5 and not state.parachute_deployed:
                self.particles.emit_smoke(nozzle_x, nozzle_y, count=1)

        self.particles.update(dt_frame)

        # Trail (cada cierta distancia)
        if not self.trail or (
            abs(self.trail[-1][0] - cx_px) + abs(self.trail[-1][1] - cy_px) > 4
        ):
            self.trail.append((cx_px, cy_px))
        if len(self.trail) > 600:
            self.trail = self.trail[-600:]

        if self.simulator.finished:
            self.show_results = True

    def _compute_visual_angle(self) -> float:
        """Ángulo de rotación del sprite del cohete (grados, 0 = apuntando arriba).

        Se alinea con el eje del cohete devuelto por el simulador (que ya
        considera el weathercocking por viento).
        """
        st = self.simulator.state
        if st.parachute_deployed:
            return 0.0
        # Eje del cohete = velocidad relativa al aire (o dirección de lanzamiento si va lento)
        ax, ay = self.simulator._rocket_axis(st.vx_ms, st.vy_ms)
        # 0° apuntando arriba → atan2(ax, ay) en grados
        return math.degrees(math.atan2(ax, ay))

    # ------------------------------------------------------------------
    def _update_wind_streaks(self, dt: float) -> None:
        if abs(self.wind_mps) < 0.05:
            return
        # Velocidad visual proporcional al viento (px/s)
        speed_px = self.wind_mps * 20.0
        for s in self._wind_streaks:
            s[0] += speed_px * dt
            if s[0] < -30:
                s[0] = self.ui.window_width + 10
            elif s[0] > self.ui.window_width + 30:
                s[0] = -10

    def _draw_wind_streaks(self) -> None:
        if abs(self.wind_mps) < 0.05:
            return
        sign = 1 if self.wind_mps > 0 else -1
        for sx, sy, length in self._wind_streaks:
            x0, x1 = int(sx), int(sx + sign * length)
            pygame.draw.line(self.screen, (255, 255, 255, 90), (x0, int(sy)), (x1, int(sy)), 1)

    def draw(self) -> None:
        sprites.draw_background(self.screen, self.ui.bg_color_top, self.ui.bg_color_bottom)

        # Actualizar y dibujar streaks de viento detrás de todo
        self._update_wind_streaks(1.0 / max(self.ui.fps, 1))
        self._draw_wind_streaks()

        # Suelo con plataforma en x=0
        offset_x_px = (0.0 - self.camera.center_x_m) * self.camera.scale_px_per_m
        sprites.draw_ground(self.screen, self.camera.ground_y_screen, self.ui.ground_color,
                            camera_offset_x=-offset_x_px)

        sprites.draw_altitude_markers(self.screen, self.camera, self.max_altitude_seen)
        sprites.draw_predicted_line(self.screen, self.camera, self.predicted_altitude)
        sprites.draw_trail(self.screen, self.trail)

        self.particles.draw(self.screen)

        # Cohete
        state = self.simulator.state
        cx_px, cy_px = self.camera.world_to_screen(state.x_m, state.altitude_m)
        rocket_h_px = self.camera.meters_to_px(self.rocket.body_length_m) + 16
        rocket_w_px = max(rocket_h_px // 4, 10)
        angle_deg = self._compute_visual_angle()

        # Paracaídas arriba del cohete con cuerdas largas
        if state.parachute_deployed:
            # Diámetro visual: escalado físico + buen padding para que se vea grande
            chute_d_px = max(
                self.camera.meters_to_px(self.rocket.parachute_diameter_m) + 60,
                rocket_h_px * 3,           # mínimo 3× la altura del cohete
            )
            # Separación vertical entre la cúpula y el cohete (cuerdas largas)
            cord_length_px = max(rocket_h_px * 2, 70)
            rocket_top_y = cy_px - rocket_h_px // 2
            chute_cy = rocket_top_y - cord_length_px - chute_d_px // 2
            # Las cuerdas terminan en la parte superior del cohete
            sprites.draw_parachute(
                self.screen, cx_px, chute_cy, chute_d_px,
                state.parachute_open_fraction,
                cord_end_y=rocket_top_y,
            )

        sprites.draw_rocket(self.screen, cx_px, cy_px, rocket_h_px, rocket_w_px, angle_deg=angle_deg)

        self.hud.draw(self.screen, state, self.max_altitude_seen,
                      self.predicted_altitude, self.wind_mps)

        if self.show_results:
            self._draw_results_panel()

    # ------------------------------------------------------------------
    def _draw_results_panel(self) -> None:
        traj = self.simulator.trajectory
        w, h = 540, 360
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 230))
        pygame.draw.rect(panel, (255, 180, 60), panel.get_rect(), width=3, border_radius=10)

        title = self.font_big.render("RESULTADO", True, (255, 200, 100))
        panel.blit(title, ((w - title.get_width()) // 2, 18))

        pred = self.predicted_altitude
        real = traj.max_altitude
        error_pct = 100.0 * abs(real - pred) / max(real, 1e-6)

        rows = [
            ("Altura máx. predicha",  f"{pred:.2f} m"),
            ("Altura máx. real",      f"{real:.2f} m"),
            ("Error",                 f"{error_pct:.1f} %"),
            ("Velocidad máx.",        f"{traj.max_speed:.1f} m/s"),
            ("Alcance horizontal",    f"{traj.horizontal_range:.2f} m"),
            ("Tiempo de quemado",     f"{traj.burn_time:.2f} s"),
            ("Tiempo al apogeo",      f"{traj.apogee_time:.2f} s"),
            ("Tiempo total de vuelo", f"{traj.flight_time:.2f} s"),
        ]
        y = 80
        for label, value in rows:
            lbl = self.font_mid.render(label, True, (200, 210, 230))
            val = self.font_mid.render(value, True, (255, 255, 255))
            panel.blit(lbl, (30, y))
            panel.blit(val, (w - 30 - val.get_width(), y))
            y += 28

        hint = self.font_small.render(
            "Presiona ESPACIO para lanzar otra vez · ESC para salir",
            True, (180, 190, 210),
        )
        panel.blit(hint, ((w - hint.get_width()) // 2, h - 32))

        self.screen.blit(panel, (
            (self.ui.window_width - w) // 2,
            (self.ui.window_height - h) // 2,
        ))
