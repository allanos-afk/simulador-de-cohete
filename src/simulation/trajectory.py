"""Estructura de datos para almacenar la trayectoria completa."""
from dataclasses import dataclass, field
from typing import List


@dataclass
class TrajectoryPoint:
    t: float
    x: float
    y: float
    vx: float
    vy: float
    mass: float
    thrust: float
    drag: float
    pressure: float
    phase: str
    parachute: bool


@dataclass
class Trajectory:
    points: List[TrajectoryPoint] = field(default_factory=list)

    def append(self, point: TrajectoryPoint) -> None:
        self.points.append(point)

    @property
    def max_altitude(self) -> float:
        return max((p.y for p in self.points), default=0.0)

    @property
    def max_speed(self) -> float:
        return max((((p.vx ** 2 + p.vy ** 2) ** 0.5) for p in self.points), default=0.0)

    @property
    def max_velocity(self) -> float:
        """Componente vertical máxima (compat)."""
        return max((p.vy for p in self.points), default=0.0)

    @property
    def apogee_time(self) -> float:
        if not self.points:
            return 0.0
        return max(self.points, key=lambda p: p.y).t

    @property
    def flight_time(self) -> float:
        return self.points[-1].t if self.points else 0.0

    @property
    def burn_time(self) -> float:
        for p in self.points:
            if p.phase == "ballistic":
                return p.t
        return self.flight_time

    @property
    def horizontal_range(self) -> float:
        return self.points[-1].x if self.points else 0.0
