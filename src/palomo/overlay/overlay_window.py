"""Ventana flotante (overlay) de Palomo basada en PySide6.

Crea una ventana sin bordes, siempre encima y con fondo transparente que
muestra a la pet animada a partir de los spritesheets. La ventana tiene
el tamaño de la pet, así que el resto de la pantalla NO queda bloqueado.

Interacción: como la pet debe poder abrir su menú de acciones, esta
ventana SÍ recibe clics (emite la señal ``clicked``). Eso no rompe la
regla de seguridad: Palomo no controla el mouse ni hace clics en el
sistema; simplemente recibe TUS clics sobre su pequeño cuerpo para
mostrarte opciones.
"""

from pathlib import Path
from typing import Any, Dict, Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QLabel, QWidget

from src.palomo.overlay.sprite_loader import SpriteLoader


# Cada cuántos ms se avanza de frame en la animación del sprite.
_ANIM_INTERVAL_MS = 120


class OverlayWindow(QWidget):
    """Ventana transparente y sin bordes que muestra a la pet animada."""

    clicked = Signal()

    def __init__(self, ui_config: Dict[str, Any], sprites_dir: Optional[Path] = None):
        super().__init__()
        self._ui = ui_config
        self._pet_size = ui_config.get("pet_size", 64)

        self._configure_window()
        self._configure_pet_label()

        # Animación por frames.
        self._loader = SpriteLoader(sprites_dir or Path("."), self._pet_size)
        self._frames = []
        self._frame_index = 0
        self._current_key: Optional[str] = None

        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(_ANIM_INTERVAL_MS)
        self._anim_timer.timeout.connect(self._advance_frame)
        self._anim_timer.start()

    # --- Configuración de la ventana -------------------------------------

    def _configure_window(self) -> None:
        """Aplica flags de ventana flotante, transparencia y opacidad."""
        flags = Qt.FramelessWindowHint | Qt.Tool
        if self._ui.get("always_on_top", True):
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)

        # Fondo transparente para que solo se vea el sprite.
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowOpacity(self._ui.get("opacity", 0.95))
        self.resize(self._pet_size, self._pet_size)

    def _configure_pet_label(self) -> None:
        """Prepara el contenedor donde se dibuja el sprite de la pet."""
        self.pet_label = QLabel(self)
        self.pet_label.resize(self._pet_size, self._pet_size)
        self.pet_label.move(0, 0)
        self.pet_label.setAlignment(Qt.AlignCenter)
        # Placeholder visible solo si no hay sprites disponibles.
        self.pet_label.setText("\U0001F54A")  # 🕊

    # --- Animación --------------------------------------------------------

    def set_animation(self, sprite_name: str) -> None:
        """Cambia la animación mostrada (idle / fly_* / perched).

        Solo recarga frames si el sprite cambió, para no reiniciar la
        animación en cada tick.
        """
        if sprite_name == self._current_key:
            return
        self._current_key = sprite_name
        self._frames = self._loader.frames_for(sprite_name)
        self._frame_index = 0
        self._render()

    def _advance_frame(self) -> None:
        if not self._frames:
            return
        self._frame_index = (self._frame_index + 1) % len(self._frames)
        self._render()

    def _render(self) -> None:
        if self._frames:
            self.pet_label.setText("")
            self.pet_label.setPixmap(self._frames[self._frame_index])

    # --- Interacción ------------------------------------------------------

    def mousePressEvent(self, event) -> None:
        """Avisa de un clic sobre la pet para abrir su menú de acciones."""
        self.clicked.emit()
        event.accept()

    # --- click_through (opcional, para el futuro) -------------------------

    def enable_click_through(self) -> None:
        """Hace que los clics atraviesen la ventana.

        Encapsulado aparte porque su efecto depende del compositor
        (X11 / Wayland). No se usa por defecto en la v0.1 porque la pet
        necesita recibir clics para su menú de interacción, pero queda
        disponible para modos futuros sin menú.
        """
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)

    def disable_click_through(self) -> None:
        """Vuelve a hacer que la ventana reciba eventos del ratón."""
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)

    # --- Posición ---------------------------------------------------------

    def move_pet(self, x: int, y: int) -> None:
        """Mueve la ventana a la posición global ``(x, y)``."""
        self.move(int(x), int(y))
