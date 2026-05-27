"""Punto de entrada del simulador de cohete 2D.

Estado machine: INPUT -> SIMULATION -> (loop back to INPUT con ESPACIO).
"""
import sys
import pygame

from config.default_config import DEFAULT_ROCKET, DEFAULT_SIM, DEFAULT_UI
from src.ui.input_screen import InputScreen
from src.visualization.renderer import SimulationRenderer


STATE_INPUT = "input"
STATE_SIM = "simulation"


def main() -> int:
    pygame.init()
    pygame.display.set_caption("Simulador de Cohete 2D — Agua/Aire Comprimido")
    screen = pygame.display.set_mode((DEFAULT_UI.window_width, DEFAULT_UI.window_height))
    clock = pygame.time.Clock()

    state = STATE_INPUT
    input_screen = InputScreen(screen, DEFAULT_UI, DEFAULT_ROCKET)
    renderer: SimulationRenderer | None = None
    running = True

    while running:
        dt = clock.tick(DEFAULT_UI.fps) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if state == STATE_SIM:
                    # Volver al menú
                    state = STATE_INPUT
                    renderer = None
                    continue
                running = False
                break

            if state == STATE_INPUT:
                action = input_screen.handle_event(event)
                if action == "launch":
                    renderer = SimulationRenderer(
                        screen, DEFAULT_UI, DEFAULT_ROCKET, DEFAULT_SIM,
                        input_screen.pressure_psi,
                        input_screen.wind_mps,
                    )
                    state = STATE_SIM
            elif state == STATE_SIM:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    if renderer and renderer.show_results:
                        state = STATE_INPUT
                        renderer = None

        if state == STATE_INPUT:
            input_screen.update(dt)
            input_screen.draw()
        elif state == STATE_SIM and renderer is not None:
            renderer.update(dt)
            renderer.draw()

        pygame.display.flip()

    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
