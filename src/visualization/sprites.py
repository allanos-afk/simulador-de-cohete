"""Dibujo vectorial del cohete (botella), paracaídas y escenario."""
import math
import pygame


def _build_bottle_surface(height_px: int, width_px: int) -> pygame.Surface:
    """Genera la superficie del cohete con forma de botella plástica.

    Eje: el cohete apunta hacia arriba (ojiva arriba, tobera abajo).
    """
    h = max(height_px, 60)
    w = max(width_px, 14)
    margin = max(w, 12)

    surf_w = w * 3 + margin * 2
    surf_h = h + margin * 2
    surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    cx = surf_w // 2
    top_y = margin                       # parte superior del cohete (ojiva)
    bottom_y = margin + h                # base (cuello/tobera)

    body_color = (240, 245, 250)
    body_shadow = (180, 195, 210)
    cap_color = (220, 60, 60)
    cap_shadow = (160, 30, 30)
    label_color = (255, 195, 60)
    label_border = (200, 130, 20)
    text_color = (40, 40, 60)
    fin_color = (60, 130, 220)
    fin_shadow = (35, 90, 170)
    neck_color = (220, 230, 240)

    # Proporciones de botella (de arriba hacia abajo)
    nose_h = int(h * 0.10)               # ojiva/punta
    shoulder_h = int(h * 0.10)           # hombro (transición de cuello a cuerpo) — invertido para botella al revés
    body_h = int(h * 0.55)               # cuerpo cilíndrico
    taper_h = int(h * 0.10)              # cono inferior hacia el cuello
    neck_h = h - nose_h - shoulder_h - body_h - taper_h
    neck_w = max(int(w * 0.32), 5)

    # ----- Ojiva cónica (tapón rojo) -----
    nose_tip = (cx, top_y)
    nose_l = (cx - neck_w // 2 - 2, top_y + nose_h)
    nose_r = (cx + neck_w // 2 + 2, top_y + nose_h)
    pygame.draw.polygon(surf, cap_color, [nose_tip, nose_l, nose_r])
    pygame.draw.polygon(surf, cap_shadow, [nose_tip, nose_l, nose_r], width=2)

    # ----- Hombro: del tapón se ensancha al cuerpo -----
    shoulder_top_l = nose_l
    shoulder_top_r = nose_r
    shoulder_bot_l = (cx - w // 2, top_y + nose_h + shoulder_h)
    shoulder_bot_r = (cx + w // 2, top_y + nose_h + shoulder_h)
    pygame.draw.polygon(surf, body_color, [shoulder_top_l, shoulder_top_r, shoulder_bot_r, shoulder_bot_l])
    # Bordes del hombro
    pygame.draw.line(surf, body_shadow, shoulder_top_l, shoulder_bot_l, 2)
    pygame.draw.line(surf, body_shadow, shoulder_top_r, shoulder_bot_r, 2)

    # ----- Cuerpo cilíndrico transparente -----
    body_top = top_y + nose_h + shoulder_h
    body_bot = body_top + body_h
    body_rect = pygame.Rect(cx - w // 2, body_top, w, body_h)
    pygame.draw.rect(surf, body_color, body_rect)
    pygame.draw.rect(surf, body_shadow, body_rect, width=2)

    # Brillo del plástico
    highlight_rect = pygame.Rect(cx - w // 3, body_top + 4, max(w // 8, 3), body_h - 8)
    pygame.draw.rect(surf, (255, 255, 255, 110), highlight_rect, border_radius=2)

    # Líneas de "agua" decorativas (curvas onduladas)
    water_top = body_top + body_h // 3
    pygame.draw.line(surf, (130, 190, 240), (cx - w // 2 + 2, water_top), (cx + w // 2 - 2, water_top), 2)

    # ----- Etiqueta -----
    label_h = body_h // 3
    label_rect = pygame.Rect(cx - w // 2 + 3, body_top + body_h // 3, w - 6, label_h)
    pygame.draw.rect(surf, label_color, label_rect, border_radius=2)
    pygame.draw.rect(surf, label_border, label_rect, width=2, border_radius=2)
    # Texto en la etiqueta
    try:
        font = pygame.font.SysFont("Arial", max(label_h // 2, 8), bold=True)
        text = font.render("H2O", True, text_color)
        if text.get_width() <= label_rect.w - 4:
            surf.blit(text, (label_rect.centerx - text.get_width() // 2,
                             label_rect.centery - text.get_height() // 2))
    except Exception:
        pass

    # ----- Cono inferior (taper hacia cuello) -----
    taper_top_l = (cx - w // 2, body_bot)
    taper_top_r = (cx + w // 2, body_bot)
    taper_bot_l = (cx - neck_w // 2, body_bot + taper_h)
    taper_bot_r = (cx + neck_w // 2, body_bot + taper_h)
    pygame.draw.polygon(surf, body_color, [taper_top_l, taper_top_r, taper_bot_r, taper_bot_l])
    pygame.draw.line(surf, body_shadow, taper_top_l, taper_bot_l, 2)
    pygame.draw.line(surf, body_shadow, taper_top_r, taper_bot_r, 2)

    # ----- Cuello (botella invertida — el cuello apunta hacia abajo, es la tobera) -----
    neck_top = body_bot + taper_h
    neck_bot = neck_top + neck_h
    neck_rect = pygame.Rect(cx - neck_w // 2, neck_top, neck_w, neck_h)
    pygame.draw.rect(surf, neck_color, neck_rect)
    pygame.draw.rect(surf, body_shadow, neck_rect, width=2)
    # Anillo del cuello
    pygame.draw.line(surf, body_shadow, (cx - neck_w // 2, neck_top + neck_h // 3),
                     (cx + neck_w // 2, neck_top + neck_h // 3), 2)

    # ----- Aletas (estilizadas en azul) -----
    fin_top = body_top + int(body_h * 0.55)
    fin_bot = body_bot + taper_h // 2
    fin_outer = int(w * 0.55)
    # Aleta izquierda
    fin_l_pts = [
        (cx - w // 2, fin_top),
        (cx - w // 2 - fin_outer, fin_bot),
        (cx - w // 2, fin_bot - 2),
    ]
    pygame.draw.polygon(surf, fin_color, fin_l_pts)
    pygame.draw.polygon(surf, fin_shadow, fin_l_pts, width=2)
    # Aleta derecha
    fin_r_pts = [
        (cx + w // 2, fin_top),
        (cx + w // 2 + fin_outer, fin_bot),
        (cx + w // 2, fin_bot - 2),
    ]
    pygame.draw.polygon(surf, fin_color, fin_r_pts)
    pygame.draw.polygon(surf, fin_shadow, fin_r_pts, width=2)

    return surf


def draw_rocket(surface: pygame.Surface, cx: int, cy: int,
                height_px: int, width_px: int,
                angle_deg: float = 0.0) -> tuple[int, int]:
    """Dibuja el cohete-botella centrado en (cx, cy) con rotación opcional.

    angle_deg = 0  → cohete apuntando hacia arriba (eje y de pantalla negativo).
    Devuelve la posición aproximada de la tobera (parte inferior, donde sale el agua).
    """
    bottle = _build_bottle_surface(height_px, width_px)
    if abs(angle_deg) > 0.5:
        bottle = pygame.transform.rotate(bottle, angle_deg)
    rect = bottle.get_rect(center=(cx, cy))
    surface.blit(bottle, rect)

    # Tobera (en coordenadas del cohete sin rotar es la parte inferior).
    # Para rotación, calcular el offset desde el centro hacia abajo.
    h = max(height_px, 60)
    offset = h // 2
    rad = math.radians(angle_deg)
    # Hacia "abajo" del cohete = sentido contrario al eje del sprite.
    # Como rotamos el sprite, el "abajo del cohete" en pantalla es (sin(angle), cos(angle)) hacia abajo.
    nx = cx + int(offset * math.sin(rad))
    ny = cy + int(offset * math.cos(rad))
    return nx, ny


def draw_parachute(surface: pygame.Surface, cx: int, cy: int,
                   diameter_px: int, open_fraction: float,
                   cord_end_y: int | None = None) -> None:
    """Dibuja un paracaídas con cúpula multicolor y cuerdas largas hacia el cohete.

    cord_end_y: posición vertical donde convergen las cuerdas (típicamente
    la parte superior del cohete). Si es None, usa una longitud por defecto.
    """
    diameter_px = max(int(diameter_px * (0.4 + 0.6 * open_fraction)), 10)
    radius = diameter_px // 2
    if radius < 4:
        return

    chute_top = cy - radius
    rect = pygame.Rect(cx - radius, chute_top, diameter_px, radius)

    # Gajos alternados de colores
    n_panels = 8
    colors = [(220, 60, 80), (240, 220, 90), (90, 180, 220), (240, 230, 230)]
    for i in range(n_panels):
        a0 = math.pi + i * (math.pi / n_panels)
        a1 = math.pi + (i + 1) * (math.pi / n_panels)
        pts = [(cx, cy)]
        steps = 8
        for s in range(steps + 1):
            t = s / steps
            a = a0 + (a1 - a0) * t
            px = cx + radius * math.cos(a)
            py = cy + radius * math.sin(a)
            pts.append((px, py))
        color = colors[i % len(colors)]
        pygame.draw.polygon(surface, color, pts)
        pygame.draw.polygon(surface, (40, 30, 30), pts, width=1)

    pygame.draw.arc(surface, (40, 30, 30), rect.inflate(0, radius), math.pi, 2 * math.pi, 2)

    # Cuerdas largas: desde varios puntos del borde de la cúpula hasta el cohete
    cord_color = (50, 50, 55)
    if cord_end_y is None:
        cord_end_y = cy + radius * 5    # mucho más largas que antes (era *2)
    n_cords = 7
    for i in range(n_cords):
        t = i / (n_cords - 1)
        a = math.pi + math.pi * t
        sx = cx + int(radius * math.cos(a))
        sy = cy + int(radius * math.sin(a))
        # Convergen ligeramente: extremos hacia los bordes del cohete, central al medio
        end_x_offset = int((radius * 0.15) * math.cos(a))
        pygame.draw.line(surface, cord_color, (sx, sy), (cx + end_x_offset, cord_end_y), 1)


def draw_unimayor_logo(surface: pygame.Surface, cx: int, cy: int, size: int,
                       blue=(15, 55, 130), yellow=(255, 205, 30)) -> None:
    """Logo estilizado del Camarín (símbolo de UNIMAYOR).

    Representación geométrica simplificada: estructura arquitectónica con tres
    ventanas — dos rectangulares a los lados y una circular al centro, sobre
    fondo azul institucional con detalle dorado.
    """
    # Marco exterior circular azul
    radius = size // 2
    pygame.draw.circle(surface, blue, (cx, cy), radius)
    pygame.draw.circle(surface, yellow, (cx, cy), radius, width=max(2, size // 40))

    # Fachada rectangular interior (representando la pared del camarín)
    facade_w = int(size * 0.62)
    facade_h = int(size * 0.55)
    facade = pygame.Rect(cx - facade_w // 2, cy - facade_h // 2, facade_w, facade_h)
    pygame.draw.rect(surface, (240, 235, 215), facade, border_radius=max(2, size // 50))
    pygame.draw.rect(surface, yellow, facade, width=2, border_radius=max(2, size // 50))

    # Cornisa superior decorativa (línea horizontal de hombros)
    cornice_y = facade.top + facade_h // 5
    pygame.draw.line(surface, blue, (facade.left + 6, cornice_y),
                     (facade.right - 6, cornice_y), 2)

    # Tres ventanas: ojo central redondo + dos rectangulares laterales
    window_color = blue
    window_border = yellow
    # Ventana central circular ("el ojo que mira al cosmos")
    eye_r = max(int(size * 0.10), 4)
    pygame.draw.circle(surface, window_color, (cx, cy + size // 30), eye_r)
    pygame.draw.circle(surface, window_border, (cx, cy + size // 30), eye_r, width=2)
    # Cruz interna del ojo
    pygame.draw.line(surface, window_border,
                     (cx - eye_r + 1, cy + size // 30),
                     (cx + eye_r - 1, cy + size // 30), 1)
    pygame.draw.line(surface, window_border,
                     (cx, cy + size // 30 - eye_r + 1),
                     (cx, cy + size // 30 + eye_r - 1), 1)

    # Ventanas laterales rectangulares
    win_w = max(int(size * 0.10), 4)
    win_h = max(int(size * 0.20), 8)
    side_gap = int(size * 0.20)
    for dx in (-side_gap, side_gap):
        win = pygame.Rect(cx + dx - win_w // 2, cy - win_h // 3, win_w, win_h)
        pygame.draw.rect(surface, window_color, win)
        pygame.draw.rect(surface, window_border, win, width=1)
        # Cruz interna
        pygame.draw.line(surface, window_border,
                         (win.centerx, win.top + 1),
                         (win.centerx, win.bottom - 1), 1)
        pygame.draw.line(surface, window_border,
                         (win.left + 1, win.centery),
                         (win.right - 1, win.centery), 1)

    # Base/zócalo
    base_h = max(int(size * 0.06), 3)
    base = pygame.Rect(facade.left - 2, facade.bottom - base_h, facade_w + 4, base_h)
    pygame.draw.rect(surface, yellow, base)


def draw_background(surface: pygame.Surface, color_top, color_bottom) -> None:
    h = surface.get_height()
    for y in range(h):
        t = y / h
        r = int(color_top[0] * (1 - t) + color_bottom[0] * t)
        g = int(color_top[1] * (1 - t) + color_bottom[1] * t)
        b = int(color_top[2] * (1 - t) + color_bottom[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (surface.get_width(), y))


def draw_ground(surface: pygame.Surface, ground_y: int, color, camera_offset_x: float = 0.0) -> None:
    w = surface.get_width()
    pygame.draw.rect(surface, color, (0, ground_y, w, surface.get_height() - ground_y))
    pygame.draw.line(surface, (40, 60, 30), (0, ground_y), (w, ground_y), 2)
    # Plataforma de lanzamiento (origen del mundo)
    plat_cx = w // 2 - int(camera_offset_x)
    if 0 <= plat_cx <= w:
        pygame.draw.rect(surface, (90, 90, 100), (plat_cx - 40, ground_y - 6, 80, 6))
        pygame.draw.rect(surface, (60, 60, 70), (plat_cx - 40, ground_y - 6, 80, 6), width=2)


def draw_altitude_markers(surface: pygame.Surface, camera, max_alt_m: float) -> None:
    font = pygame.font.SysFont("Arial", 12)
    step = _nice_step(max_alt_m)
    h_max = max_alt_m + camera.margin_top_m
    y = step
    while y <= h_max:
        _, sy = camera.world_to_screen(camera.center_x_m, y)
        if 0 < sy < surface.get_height():
            pygame.draw.line(surface, (255, 255, 255, 80), (0, sy), (surface.get_width(), sy), 1)
            label = font.render(f"{int(y)} m", True, (230, 230, 230))
            surface.blit(label, (8, sy - 14))
        y += step


def _nice_step(max_alt: float) -> float:
    if max_alt <= 30:
        return 5
    if max_alt <= 80:
        return 10
    if max_alt <= 200:
        return 25
    if max_alt <= 500:
        return 50
    return 100


def draw_predicted_line(surface: pygame.Surface, camera, predicted_alt_m: float) -> None:
    _, sy = camera.world_to_screen(camera.center_x_m, predicted_alt_m)
    if 0 < sy < surface.get_height():
        color = (255, 180, 60)
        dash_w = 12
        gap = 8
        x = 0
        while x < surface.get_width():
            pygame.draw.line(surface, color, (x, sy), (x + dash_w, sy), 2)
            x += dash_w + gap
        font = pygame.font.SysFont("Arial", 13, bold=True)
        label = font.render(f"Predicha: {predicted_alt_m:.1f} m", True, color)
        surface.blit(label, (surface.get_width() - label.get_width() - 14, sy - 18))


def draw_trail(surface: pygame.Surface, points: list[tuple[int, int]]) -> None:
    if len(points) < 2:
        return
    s = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
    for i in range(1, len(points)):
        alpha = int(255 * (i / len(points)))
        color = (255, 200, 100, alpha)
        pygame.draw.line(s, color, points[i - 1], points[i], 2)
    surface.blit(s, (0, 0))
