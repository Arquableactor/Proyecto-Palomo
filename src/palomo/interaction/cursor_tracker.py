"""Lectura de la posición del cursor real.

REGLA DE SEGURIDAD: este módulo SOLO lee la posición del cursor. Nunca
lo mueve ni genera clics. Usa la API de Qt (``QCursor.pos()``), por lo
que no requiere librerías de automatización (pynput, xdotool, etc.).
"""

from typing import Optional, Tuple


Point = Tuple[int, int]


class CursorTracker:
    """Devuelve la posición global actual del cursor del sistema."""

    def __init__(self) -> None:
        # Se importa Qt de forma perezosa para que los módulos puramente
        # lógicos (y los tests) no dependan de tener PySide6 instalado.
        self._qcursor = None

    def _ensure_backend(self) -> None:
        if self._qcursor is None:
            from PySide6.QtGui import QCursor  # import perezoso

            self._qcursor = QCursor

    def get_position(self) -> Optional[Point]:
        """Posición global ``(x, y)`` del cursor, o ``None`` si no hay backend."""
        try:
            self._ensure_backend()
        except ImportError:
            return None

        pos = self._qcursor.pos()
        return (pos.x(), pos.y())
