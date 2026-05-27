"""Cámara 2D que sigue al cohete con zoom adaptativo en x e y."""
from dataclasses import dataclass


@dataclass
class Camera:
    screen_width: int
    screen_height: int
    target_altitude_m: float = 0.0
    center_x_m: float = 0.0                  # Centro horizontal en mundo (m)
    scale_px_per_m: float = 10.0
    ground_y_screen: int = 0
    margin_top_m: float = 20.0
    margin_bottom_m: float = 5.0

    def follow(self, x_m: float, altitude_m: float,
               max_altitude_seen_m: float, max_abs_x_seen_m: float) -> None:
        """Ajusta escala y centro para que el suelo, el cohete y la trayectoria
        sean visibles. Mantiene un mínimo de escala para que el cohete no
        se vea minúsculo."""
        # Escala vertical
        visible_height_m = max(max_altitude_seen_m + self.margin_top_m, 30.0)
        usable_h_px = self.screen_height - 80
        scale_v = usable_h_px / visible_height_m

        # Escala horizontal — basada en el alcance máximo visto (más margen)
        visible_width_m = max(2 * (max_abs_x_seen_m + 8.0), 40.0)
        usable_w_px = self.screen_width - 40
        scale_h = usable_w_px / visible_width_m

        # Usamos la menor para que todo quepa
        self.scale_px_per_m = max(min(scale_v, scale_h), 3.0)
        self.ground_y_screen = self.screen_height - 40
        self.target_altitude_m = altitude_m
        # Centramos a la mitad del recorrido horizontal para mantener todo visible
        self.center_x_m = x_m * 0.5

    def world_to_screen(self, x_m: float, y_m: float) -> tuple[int, int]:
        cx = self.screen_width // 2
        sx = int(cx + (x_m - self.center_x_m) * self.scale_px_per_m)
        sy = int(self.ground_y_screen - y_m * self.scale_px_per_m)
        return sx, sy

    def meters_to_px(self, m: float) -> int:
        return max(int(m * self.scale_px_per_m), 1)
