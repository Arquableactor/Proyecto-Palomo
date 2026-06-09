"""Selección de destinos para el modo Wander (deambular).

Elige puntos dentro del área segura que estén lo bastante lejos del
punto actual, para que el movimiento se note (y no haga microsaltos).
"""

from typing import Tuple

from src.palomo.movement.screen_bounds import ScreenBoundsHelper
from src.palomo.pet.movement import distance


Point = Tuple[int, int]


class TargetPointSelector:
    """Propone el siguiente punto al que deambular."""

    def __init__(self, bounds: ScreenBoundsHelper, min_distance: float, rng):
        self.bounds = bounds
        self.min_distance = min_distance
        self.rng = rng

    def next_point(self, current: Point, attempts: int = 12) -> Point:
        """Punto seguro a ≥ ``min_distance`` del actual.

        Hace varios intentos; si no encuentra uno lo bastante lejos
        (pantallas pequeñas), devuelve el último candidato igualmente
        dentro del área segura.
        """
        candidate = self.bounds.random_point(self.rng)
        for _ in range(attempts):
            candidate = self.bounds.random_point(self.rng)
            if distance(current[0], current[1], candidate[0], candidate[1]) >= self.min_distance:
                return candidate
        return candidate
