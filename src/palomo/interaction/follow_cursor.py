"""Modo follow cursor: Palomo sigue al cursor sin taparlo.

Solo se activa si el usuario lo habilita (``allow_follow_cursor``). Su
responsabilidad es LEER la posición del cursor y recordar la distancia
(margen) que debe mantenerse respecto a él. El movimiento suave en sí
(inercia, frenado) lo calcula ``PalomoPet.follow_cursor`` con las
funciones de ``pet/movement.py``.

No controla ni mueve el cursor: únicamente lo observa a través de
``CursorTracker``.
"""

from typing import Optional, Tuple

from src.palomo.interaction.cursor_tracker import CursorTracker


Point = Tuple[int, int]


class FollowCursor:
    """Lee el cursor y guarda el margen que Palomo mantiene con él."""

    def __init__(self, tracker: CursorTracker, distance: int = 60):
        self.tracker = tracker
        # Margen (px) que se mantiene respecto al cursor para no taparlo.
        self.distance = distance

    def cursor_position(self) -> Optional[Point]:
        """Devuelve la posición actual del cursor, o ``None`` si no se lee."""
        return self.tracker.get_position()
