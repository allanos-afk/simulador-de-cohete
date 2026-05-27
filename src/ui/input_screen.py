"""Pantalla inicial UNIMAYOR — Institución Universitaria Colegio Mayor del Cauca.

Contiene la identidad institucional + sliders de presión y viento + altura
esperada en vivo + botón LANZAR.
"""
import math
import os
import pygame

from config.default_config import RocketConfig, UIConfig
from src.simulation.predictor import predict_max_altitude
from src.ui.controls import Slider, Button
from src.visualization import sprites


# Logos oficiales de UNIMAYOR descargados a la carpeta assets/
_LOGO_CANDIDATES = [
    "assets/escudo.jpg",            # logo oficial completo (escudo + texto institucional)
    "assets/unimayor_logo.png",
    "assets/logo.png",
    "assets/unimayor.png",
]


class InputScreen:
    def __init__(self, screen: pygame.Surface, ui: UIConfig, rocket: RocketConfig):
        self.screen = screen
        self.ui = ui
        self.rocket = rocket
        self.w = ui.window_width
        self.h = ui.window_height

        slider_w = 460
        # Presión
        self.pressure_slider = Slider(
            x=(self.w - slider_w) // 2,
            y=self.h // 2 + 30,
            w=slider_w,
            h=14,
            min_value=ui.pressure_min_psi,
            max_value=ui.pressure_max_psi,
            value=ui.pressure_default_psi,
            label="PRESIÓN INICIAL DEL TANQUE",
            unit="psi",
        )
        # Viento
        self.wind_slider = Slider(
            x=(self.w - slider_w) // 2,
            y=self.h // 2 + 130,
            w=slider_w,
            h=14,
            min_value=ui.wind_min_mps,
            max_value=ui.wind_max_mps,
            value=ui.wind_default_mps,
            label="VIENTO HORIZONTAL  (− izq · + der)",
            unit="m/s",
        )

        btn_w, btn_h = 260, 60
        self.launch_button = Button(
            x=(self.w - btn_w) // 2,
            y=self.h - 110,
            w=btn_w,
            h=btn_h,
            text="LANZAR",
        )

        # Tipografías: intenta Futura/Helvetica (UNIMAYOR), cae a fuente disponible
        self.font_title = self._try_fonts(["Futura", "Helvetica", "Arial"], 42, bold=True)
        self.font_institution = self._try_fonts(["Futura", "Helvetica", "Arial"], 18, bold=True)
        self.font_sub = self._try_fonts(["Futura", "Helvetica", "Arial"], 15)
        self.font_pred_label = self._try_fonts(["Futura", "Arial"], 14, bold=True)
        self.font_pred_value = pygame.font.SysFont("Consolas", 44, bold=True)
        self.font_footer = self._try_fonts(["Futura", "Helvetica", "Arial"], 12)

        # Intentar cargar logo oficial si está disponible
        self.logo_image: pygame.Surface | None = self._load_logo()

        self._anim_t = 0.0

    @staticmethod
    def _try_fonts(names: list[str], size: int, bold: bool = False) -> pygame.font.Font:
        for n in names:
            try:
                f = pygame.font.SysFont(n, size, bold=bold)
                if f is not None:
                    return f
            except Exception:
                continue
        return pygame.font.SysFont("Arial", size, bold=bold)

    @staticmethod
    def _load_logo() -> pygame.Surface | None:
        for path in _LOGO_CANDIDATES:
            if os.path.exists(path):
                try:
                    return pygame.image.load(path).convert_alpha()
                except Exception:
                    pass
        return None

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        self._anim_t += dt

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return "launch"
        self.pressure_slider.handle_event(event)
        self.wind_slider.handle_event(event)
        if self.launch_button.handle_event(event):
            return "launch"
        return None

    @property
    def pressure_psi(self) -> float:
        return self.pressure_slider.value

    @property
    def wind_mps(self) -> float:
        return self.wind_slider.value

    # ------------------------------------------------------------------
    def draw(self) -> None:
        # Fondo: gradiente azul institucional
        self._draw_brand_background()

        # Banda superior institucional (logo + nombre)
        self._draw_institution_header()

        # Plataforma decorativa al fondo (sin cohete: deja libre el centro para el botón)
        ground_y = self.h - 40
        sprites.draw_ground(self.screen, ground_y, self.ui.ground_color)

        # Cohetes decorativos pequeños a los costados (no compiten con el botón)
        rocket_h = 60
        rocket_w = 16
        sprites.draw_rocket(self.screen, 110, ground_y - rocket_h // 2 - 6,
                            rocket_h, rocket_w)
        sprites.draw_rocket(self.screen, self.w - 110, ground_y - rocket_h // 2 - 6,
                            rocket_h, rocket_w)

        # Banderines de viento si hay
        self._draw_wind_indicator(ground_y)

        # Bloque central: predicción de altura
        predicted = predict_max_altitude(self.pressure_psi, self.rocket)
        pred_label = self.font_pred_label.render(
            "ALTURA ESPERADA (sin viento)", True, (200, 210, 230),
        )
        pred_value = self.font_pred_value.render(
            f"{predicted:.1f} m", True, self.ui.brand_yellow,
        )
        self.screen.blit(pred_label, ((self.w - pred_label.get_width()) // 2, 175))
        self.screen.blit(pred_value, ((self.w - pred_value.get_width()) // 2, 200))

        # Sliders y botón
        self.pressure_slider.draw(self.screen)
        self.wind_slider.draw(self.screen)
        self.launch_button.draw(self.screen)

        # Footer institucional
        footer = self.font_footer.render(
            "Arrastra los sliders · ENTER o el botón para lanzar · ESC para salir",
            True, (180, 190, 210),
        )
        self.screen.blit(footer, ((self.w - footer.get_width()) // 2, self.h - 22))

    # ------------------------------------------------------------------
    def _draw_brand_background(self) -> None:
        """Gradiente azul institucional con leve viñeta."""
        top = self.ui.brand_blue_dark
        bot = (self.ui.bg_color_bottom[0] // 2, self.ui.bg_color_bottom[1] // 2,
               self.ui.bg_color_bottom[2] // 2 + 30)
        sprites.draw_background(self.screen, top, bot)

        # Estrellas tenues arriba
        for i in range(60):
            x = (i * 137) % self.w
            y = (i * 53) % (self.h // 3)
            twinkle = 0.5 + 0.5 * math.sin(self._anim_t * 2 + i)
            c = int(150 + 100 * twinkle)
            pygame.draw.circle(self.screen, (c, c, c), (x, y), 1)

    def _draw_institution_header(self) -> None:
        """Banda superior con el escudo oficial UNIMAYOR.

        Si el logo oficial está disponible (assets/escudo.jpg) lo usa
        manteniendo su proporción. Si no, dibuja el Camarín estilizado.
        """
        band_h = 110
        band = pygame.Surface((self.w, band_h), pygame.SRCALPHA)
        band.fill((*self.ui.brand_blue_dark, 220))
        pygame.draw.line(band, self.ui.brand_yellow, (0, band_h - 3), (self.w, band_h - 3), 3)
        self.screen.blit(band, (0, 0))

        # Logo oficial a la izquierda — preservando proporción
        target_h = band_h - 16
        if self.logo_image is not None:
            ow, oh = self.logo_image.get_size()
            scale = target_h / oh
            new_w = max(int(ow * scale), 1)
            scaled = pygame.transform.smoothscale(self.logo_image, (new_w, target_h))
            self.screen.blit(scaled, (20, (band_h - target_h) // 2))
            logo_right_x = 20 + new_w
        else:
            # Fallback: Camarín estilizado + texto
            sprites.draw_unimayor_logo(
                self.screen, 55, band_h // 2, target_h,
                blue=self.ui.brand_blue, yellow=self.ui.brand_yellow,
            )
            logo_right_x = 95
            # Texto institucional al lado (solo cuando no hay logo oficial)
            line1 = self.font_institution.render(
                self.ui.institution_name, True, (255, 255, 255),
            )
            line2 = pygame.font.SysFont("Arial", 28, bold=True).render(
                self.ui.institution_short, True, self.ui.brand_yellow,
            )
            self.screen.blit(line1, (logo_right_x + 14, 20))
            self.screen.blit(line2, (logo_right_x + 14, 48))
            logo_right_x += 14 + max(line1.get_width(), line2.get_width())

        # Separador vertical y descripción del proyecto a la derecha
        sep_x = logo_right_x + 28
        pygame.draw.line(self.screen, self.ui.brand_yellow,
                         (sep_x, 12), (sep_x, band_h - 12), 2)
        proj_lbl = self.font_footer.render("PROYECTO ACADÉMICO", True, (200, 215, 240))
        proj_val1 = self.font_institution.render(
            "Simulador de Cohete 2D", True, self.ui.brand_yellow,
        )
        proj_val2 = self.font_sub.render(
            "Modelo físico de cohete de agua propulsado por aire comprimido",
            True, (220, 230, 245),
        )
        self.screen.blit(proj_lbl, (sep_x + 16, 14))
        self.screen.blit(proj_val1, (sep_x + 16, 32))
        self.screen.blit(proj_val2, (sep_x + 16, 56))

        # Créditos: estudiantes que presentan el software
        credits_lbl = self.font_footer.render(
            "SOFTWARE BY", True, self.ui.brand_yellow,
        )
        credits_val = self.font_sub.render(
            "Ana Sofía Llanos Ñañez   ·   Natalia Ortega Carvajal",
            True, (255, 255, 255),
        )
        self.screen.blit(credits_lbl, (sep_x + 16, 78))
        self.screen.blit(credits_val, (sep_x + 16 + credits_lbl.get_width() + 10, 78))

    def _draw_wind_indicator(self, ground_y: int) -> None:
        wind = self.wind_mps
        if abs(wind) < 0.1:
            return
        sign = 1 if wind > 0 else -1
        speed_factor = min(abs(wind) / 10.0, 1.0)
        arrow_y = ground_y - 30
        arrow_cx = self.w - 130 if sign > 0 else 130
        arrow_len = int(40 + 60 * speed_factor)
        color = self.ui.brand_yellow
        start_x = arrow_cx - sign * arrow_len // 2
        end_x = arrow_cx + sign * arrow_len // 2
        pygame.draw.line(self.screen, color, (start_x, arrow_y), (end_x, arrow_y), 3)
        pygame.draw.polygon(self.screen, color, [
            (end_x, arrow_y),
            (end_x - sign * 12, arrow_y - 6),
            (end_x - sign * 12, arrow_y + 6),
        ])
        f = pygame.font.SysFont("Arial", 13, bold=True)
        lbl = f.render(f"{abs(wind):.1f} m/s", True, color)
        self.screen.blit(lbl, (arrow_cx - lbl.get_width() // 2, arrow_y + 8))
