# Simulador de Cohete 2D — Agua/Aire Comprimido

Simulador físico de un cohete de agua propulsado por aire comprimido, con animación en Pygame.

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

1. Ingresa la **presión inicial** del tanque (en psi, rango 15–150).
2. Verás la **altura esperada** calculada por el modelo físico.
3. Presiona **LANZAR** y observa la animación completa (ascenso, apogeo, caída).

## Arquitectura

- `src/physics/`   — modelos físicos (atmósfera, propulsión, aerodinámica, integrador RK4)
- `src/simulation/`— simulador y predictor analítico
- `src/visualization/` — renderizado Pygame (cohete, partículas, HUD, cámara)
- `src/ui/`        — pantalla de entrada y controles
- `config/`        — parámetros del cohete y constantes
- `tests/`         — tests unitarios

## Tests

```bash
python -m pytest tests/
```
