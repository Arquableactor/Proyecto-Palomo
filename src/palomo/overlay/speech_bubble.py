"""Burbuja de texto de Palomo (base para futuras versiones).

En la v0.1 la burbuja existe solo como base estructural: puede mostrar
un texto simple junto a la pet. NO escribe en otras aplicaciones, NO
inyecta texto en el sistema y NO requiere confirmación porque no
interactúa con nada externo: es puramente decorativa.

Las futuras capacidades (mensajes de IA, explicaciones de errores) se
construirán sobre esta base, pero quedan FUERA del alcance de la v0.1.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QWidget


class SpeechBubble(QWidget):
    """Pequeño cartel de texto que acompaña a la pet (decorativo)."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.Tool | Qt.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        # La burbuja nunca intercepta clics del usuario.
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        self._label = QLabel(self)
        self._label.setStyleSheet(
            "QLabel {"
            " background: rgba(255, 255, 255, 230);"
            " border: 1px solid #888;"
            " border-radius: 8px;"
            " padding: 6px 10px;"
            " color: #222;"
            "}"
        )
        self._label.setWordWrap(True)
        self.hide()

    def show_message(self, text: str, x: int, y: int) -> None:
        """Muestra ``text`` en la posición global ``(x, y)``."""
        self._label.setText(text)
        self._label.adjustSize()
        self.resize(self._label.size())
        self.move(int(x), int(y))
        self.show()

    def clear(self) -> None:
        """Oculta la burbuja."""
        self.hide()
