"""Panel de telemetría (Heads-Up Display) durante la simulación."""
import pygame

from src.physics.rocket import RocketState
from src.utils.units import (
    format_altitude, format_velocity, format_time, pa_to_psi,
)


class HUD:
    def __init__(self, screen_size: tuple[int, int]):
        self.font = pygame.font.SysFont("Consolas", 18, bold=True)
        self.font_small = pygame.font.SysFont("Consolas", 14)
        self.font_label = pygame.font.SysFont("Arial", 13, bold=True)
        self.screen_w, self.screen_h = screen_size

    def draw(self, surface: pygame.Surface, state: RocketState,
             max_alt: float, predicted_alt: float, wind_mps: float = 0.0) -> None:
        panel_w, panel_h = 300, 240
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 200))
        pygame.draw.rect(panel, (255, 180, 60), panel.get_rect(), width=2, border_radius=6)
        surface.blit(panel, (16, 16))

        phase_color = {
            "water": (80, 200, 255),
            "air": (240, 240, 240),
            "ballistic": (255, 180, 60),
            "init": (200, 200, 200),
        }.get(state.phase, (200, 200, 200))

        chute_label = "DESPLEGADO" if state.parachute_deployed else ("listo" if state.apogee_reached else "—")
        chute_color = (120, 230, 140) if state.parachute_deployed else (180, 180, 180)

        if abs(wind_mps) < 0.05:
            wind_str = "calma"
        else:
            arrow = "→" if wind_mps > 0 else "←"
            wind_str = f"{arrow} {abs(wind_mps):.1f} m/s"

        rows = [
            ("Tiempo",     format_time(state.time_s),                   (220, 220, 220)),
            ("Altura",     format_altitude(state.altitude_m),           (255, 255, 255)),
            ("Apogeo",     format_altitude(max_alt),                    (255, 180, 60)),
            ("Velocidad",  format_velocity(state.speed_ms),             (220, 220, 220)),
            ("V vert.",    format_velocity(state.vy_ms),                (200, 220, 240)),
            ("Empuje",     f"{state.thrust_n:6.1f} N",                  (255, 120, 100)),
            ("P interna",  f"{pa_to_psi(state.pressure_pa):6.1f} psi",  (160, 220, 255)),
            ("Fase",       state.phase.upper(),                          phase_color),
            ("Paracaídas", chute_label,                                  chute_color),
            ("Viento",     wind_str,                                     (180, 220, 255)),
        ]

        x0, y0 = 28, 28
        for i, (label, value, color) in enumerate(rows):
            lbl = self.font_label.render(label, True, (160, 170, 190))
            val = self.font.render(value, True, color)
            surface.blit(lbl, (x0, y0 + i * 20))
            surface.blit(val, (x0 + 100, y0 + i * 20 - 2))

        # Banner de predicción
        pred_panel = pygame.Surface((260, 36), pygame.SRCALPHA)
        pred_panel.fill((10, 15, 30, 200))
        pygame.draw.rect(pred_panel, (255, 180, 60), pred_panel.get_rect(), width=2, border_radius=6)
        text = self.font.render(f"Predicción: {predicted_alt:.1f} m", True, (255, 200, 100))
        pred_panel.blit(text, (
            (pred_panel.get_width() - text.get_width()) // 2,
            (pred_panel.get_height() - text.get_height()) // 2,
        ))
        surface.blit(pred_panel, ((self.screen_w - 260) // 2, 16))
