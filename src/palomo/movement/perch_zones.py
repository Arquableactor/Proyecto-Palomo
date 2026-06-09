"""Selección de zonas de posado (perch).

Define varias zonas lógicas donde tiene sentido que una paloma se pose
(esquinas, bordes y laterales) y elige entre ellas, evitando repetir la
última para que el comportamiento se sienta variado.

En la v0.1 NO se detectan ventanas reales: son posiciones calculadas a
partir del tamaño de la pantalla.
"""

from typing import List, Tuple

from src.palomo.movement.screen_bounds import ScreenBoundsHelper


Point = Tuple[int, int]


class PerchZoneSelector:
    """Calcula y elige zonas estándar de posado."""

    def __init__(self, bounds: ScreenBoundsHelper, rng):
        self.bounds = bounds
        self.rng = rng
        self._last: Point = None

    def zones(self) -> List[Point]:
        """Lista de zonas de posado, todas dentro del área segura."""
        b = self.bounds
        cx = (b.min_x + b.max_x) // 2          # centro horizontal seguro
        cy = (b.min_y + b.max_y) // 2          # centro vertical seguro
        qx = b.min_x + (b.max_x - b.min_x) // 4
        q3x = b.min_x + 3 * (b.max_x - b.min_x) // 4

        return [
            # Esquinas.
            (b.min_x, b.min_y),   # superior izquierda
            (b.max_x, b.min_y),   # superior derecha
            (b.min_x, b.max_y),   # inferior izquierda
            (b.max_x, b.max_y),   # inferior derecha
            # Bordes superior e inferior (centro y cuartos).
            (cx, b.min_y),
            (qx, b.min_y),
            (q3x, b.min_y),
            (cx, b.max_y),
            (qx, b.max_y),
            (q3x, b.max_y),
            # Laterales (medio).
            (b.min_x, cy),
            (b.max_x, cy),
        ]

    def next_zone(self) -> Point:
        """Elige una zona al azar distinta de la última usada."""
        options = self.zones()
        if self._last in options and len(options) > 1:
            options = [p for p in options if p != self._last]
        chosen = self.rng.choice(options)
        self._last = chosen
        return chosen
