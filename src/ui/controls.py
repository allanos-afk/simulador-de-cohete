"""Controles reutilizables para la UI Pygame (slider, botón)."""
import pygame


class Slider:
    def __init__(self, x: int, y: int, w: int, h: int,
                 min_value: float, max_value: float, value: float,
                 label: str = "", unit: str = ""):
        self.rect = pygame.Rect(x, y, w, h)
        self.min = min_value
        self.max = max_value
        self.value = value
        self.label = label
        self.unit = unit
        self.dragging = False
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_value = pygame.font.SysFont("Consolas", 28, bold=True)

    @property
    def normalized(self) -> float:
        return (self.value - self.min) / (self.max - self.min)

    def _handle_x(self) -> int:
        return self.rect.x + int(self.normalized * self.rect.w)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Devuelve True si el valor cambió."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            # Área de agarre: barra + alrededor del handle
            grab = self.rect.inflate(20, 30)
            if grab.collidepoint(mx, my):
                self.dragging = True
                self._update_from_mouse(mx)
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_from_mouse(event.pos[0])
            return True
        return False

    def _update_from_mouse(self, mx: int) -> None:
        t = (mx - self.rect.x) / self.rect.w
        t = max(0.0, min(1.0, t))
        self.value = self.min + t * (self.max - self.min)

    def draw(self, surface: pygame.Surface) -> None:
        # Etiqueta encima
        label = self.font.render(self.label, True, (220, 230, 245))
        surface.blit(label, (self.rect.x, self.rect.y - 56))

        # Valor grande
        val_text = f"{self.value:.2f} {self.unit}"
        val_surf = self.font_value.render(val_text, True, (255, 200, 100))
        surface.blit(val_surf, (self.rect.x, self.rect.y - 36))

        # Barra de fondo
        pygame.draw.rect(surface, (40, 50, 70), self.rect, border_radius=self.rect.h // 2)
        # Barra de progreso
        prog = pygame.Rect(self.rect.x, self.rect.y, int(self.normalized * self.rect.w), self.rect.h)
        pygame.draw.rect(surface, (255, 180, 60), prog, border_radius=self.rect.h // 2)
        # Handle
        hx = self._handle_x()
        hy = self.rect.centery
        pygame.draw.circle(surface, (255, 220, 140), (hx, hy), self.rect.h)
        pygame.draw.circle(surface, (180, 120, 30), (hx, hy), self.rect.h, width=2)

        # Min/max
        f = pygame.font.SysFont("Arial", 12)
        surface.blit(f.render(f"{self.min:.0f}", True, (160, 170, 190)),
                     (self.rect.x, self.rect.y + self.rect.h + 8))
        max_lbl = f.render(f"{self.max:.0f}", True, (160, 170, 190))
        surface.blit(max_lbl,
                     (self.rect.right - max_lbl.get_width(), self.rect.y + self.rect.h + 8))


class Button:
    def __init__(self, x: int, y: int, w: int, h: int, text: str):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.hover = False
        self.pressed = False
        self.font = pygame.font.SysFont("Arial", 28, bold=True)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Devuelve True si fue clickeado."""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.rect.collidepoint(event.pos):
                self.pressed = False
                return True
            self.pressed = False
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if self.pressed:
            color = (200, 130, 30)
        elif self.hover:
            color = (255, 200, 80)
        else:
            color = (255, 180, 60)
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, (130, 80, 20), self.rect, width=3, border_radius=10)
        text_surf = self.font.render(self.text, True, (30, 25, 10))
        surface.blit(text_surf, (
            self.rect.centerx - text_surf.get_width() // 2,
            self.rect.centery - text_surf.get_height() // 2,
        ))
