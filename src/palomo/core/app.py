"""Arranque y orquestación de la aplicación Palomo.

Une las piezas de la v0.1:

* carga la configuración (``Config``);
* crea la ventana overlay animada (PySide6);
* crea la entidad ``PalomoPet`` y la conduce con ``MovementController``
  (Idle / Wander / FollowCursor / Perch / Scared);
* arranca DESACTIVADO por defecto, con activación manual desde la bandeja;
* ofrece un MENÚ DE INTERACCIÓN al hacer clic sobre la pet.

Reglas de seguridad respetadas:

* Palomo nunca controla el mouse ni hace clics en el sistema. El modo
  follow solo LEE la posición del cursor.
* La ventana tiene el tamaño de la pet; recibir tus clics sobre su cuerpo
  no bloquea el resto de la pantalla.
"""

import os
import random
import signal
import sys
from pathlib import Path

from src.palomo.core.config import Config
from src.palomo.interaction.cursor_tracker import CursorTracker
from src.palomo.movement.movement_config import MovementConfig
from src.palomo.movement.movement_controller import MovementController
from src.palomo.movement.movement_state import MovementState
from src.palomo.movement.perch_zones import PerchZoneSelector
from src.palomo.movement.screen_bounds import ScreenBoundsHelper
from src.palomo.movement.target_selector import TargetPointSelector
from src.palomo.pet.palomo_pet import PalomoPet
from src.palomo.pet.states import PalomoState


# Intervalo del loop de movimiento en milisegundos (~60 FPS).
_TICK_MS = 16
_TICK_SECONDS = _TICK_MS / 1000.0

# Acciones del menú de interacción (estado, ícono, etiqueta).
_MENU_ACTIONS = [
    (MovementState.FOLLOW_CURSOR, "\U0001F3AF", "Seguir el cursor"),
    (MovementState.WANDER, "\U0001F343", "Deambular"),
    (MovementState.PERCH, "\U0001FAB9", "Posarse"),
    (MovementState.IDLE, "\U0001F4A4", "Quedarse quieto"),
    (MovementState.SCARED, "\U0001F4A8", "Asustarse"),
]

# Carpeta de sprites (…/Proyecto-Palomo/assets/sprites/palomo).
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_SPRITES_DIR = _PROJECT_ROOT / "assets" / "sprites" / "palomo"


class PalomoApp:
    """Orquesta configuración, overlay, entidad y comportamiento."""

    def __init__(self, config: Config):
        self.config = config

        # Import perezoso de PySide6: así los módulos de lógica pueden
        # importarse y probarse sin tener Qt cargado.
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import QTimer

        from src.palomo.overlay.overlay_window import OverlayWindow

        self._qt_app = QApplication.instance() or QApplication(sys.argv)
        self._qt_app.setQuitOnLastWindowClosed(False)

        ui = config.ui
        self.overlay = OverlayWindow(ui, sprites_dir=_SPRITES_DIR)
        self.overlay.clicked.connect(self._show_interaction_menu)

        # Geometría de la pantalla.
        geo = self._qt_app.primaryScreen().geometry()
        pet_size = ui.get("pet_size", 64)

        self.pet = PalomoPet(
            x=geo.width() // 2,
            y=geo.height() // 2,
            pet_size=pet_size,
        )

        # Sistema de movimiento.
        move_cfg = MovementConfig.from_config(config)
        bounds = ScreenBoundsHelper(
            geo.width(), geo.height(), pet_size, margin=move_cfg.edge_margin
        )
        rng = random.Random()
        self.controller = MovementController(
            pet=self.pet,
            bounds=bounds,
            targets=TargetPointSelector(bounds, move_cfg.min_target_distance, rng),
            perches=PerchZoneSelector(bounds, rng),
            config=move_cfg,
            rng=rng,
        )
        self._cursor = CursorTracker()

        # Timer del loop principal. Solo actúa cuando Palomo está activado.
        self._timer = QTimer()
        self._timer.setInterval(_TICK_MS)
        self._timer.timeout.connect(self._on_tick)

        # Estado inicial: SIEMPRE desactivado por seguridad.
        self.enabled = False
        self._tray = None

    # --- Ciclo de vida ----------------------------------------------------

    def enable(self) -> None:
        """Activa a Palomo: lo muestra y arranca el loop de comportamiento."""
        if self.enabled:
            return
        self.enabled = True
        self.pet.set_state(PalomoState.IDLE)

        # Modo inicial según la configuración.
        if self.config.palomo.get("allow_follow_cursor", False):
            self.controller.set_follow(True)
        else:
            self.controller.reset_to_idle()

        self.overlay.set_animation(self.pet.current_sprite)
        self.overlay.move_pet(int(self.pet.x), int(self.pet.y))
        self.overlay.show()
        self._timer.start()
        self._sync_tray()

    def disable(self) -> None:
        """Desactiva a Palomo: detiene el loop y lo oculta."""
        self.enabled = False
        self._timer.stop()
        self.pet.set_state(PalomoState.DISABLED)
        self.overlay.hide()
        self._sync_tray()

    def toggle(self) -> None:
        self.disable() if self.enabled else self.enable()

    def restart(self) -> None:
        """Relanza la aplicación para aplicar TODOS los cambios de config.

        Re-ejecuta el proceso con los mismos argumentos. Así se recargan
        ``settings.json``, los sprites y los parámetros de UI (tamaño,
        opacidad…), no solo el comportamiento de movimiento.
        """
        self._timer.stop()
        if self._tray is not None:
            self._tray.hide()
        # Reemplaza el proceso actual; no retorna si tiene éxito.
        os.execv(sys.executable, [sys.executable, *sys.argv])

    # --- Loop -------------------------------------------------------------

    def _on_tick(self) -> None:
        if not self.enabled:
            return
        cursor = self._cursor.get_position()
        self.controller.update(_TICK_SECONDS, cursor)
        self.overlay.set_animation(self.pet.current_sprite)
        self.overlay.move_pet(int(self.pet.x), int(self.pet.y))

    # --- Menú de interacción (clic sobre la pet) -------------------------

    def _show_interaction_menu(self) -> None:
        """Muestra el menú de acciones; pausa el movimiento mientras está abierto."""
        if not self.enabled:
            return

        from PySide6.QtGui import QActionGroup, QCursor

        from src.palomo.overlay.interaction_menu import add_title, create_styled_menu

        menu = create_styled_menu()
        add_title(menu, "\U0001F54A  Palomo")

        group = QActionGroup(menu)
        group.setExclusive(True)

        for state, icon, label in _MENU_ACTIONS:
            action = menu.addAction(f"{icon}  {label}")
            action.setCheckable(True)
            action.setChecked(self._is_current(state))
            action.triggered.connect(lambda _c=False, s=state: self.controller.request(s))
            group.addAction(action)

        menu.addSeparator()
        menu.addAction("\U0001F504  Reiniciar Palomo", self.restart)
        menu.addAction("\U000023F8  Desactivar Palomo", self.disable)
        menu.addAction("\U00002716  Salir", self._qt_app.quit)

        # Spec 9: el menú abierto pausa el movimiento automático.
        self.controller.menu_open = True
        menu.exec(QCursor.pos())
        self.controller.menu_open = False

    def _is_current(self, state: MovementState) -> bool:
        if state == MovementState.FOLLOW_CURSOR:
            return self.controller.follow_enabled
        return (not self.controller.follow_enabled) and self.controller.state == state

    # --- Bandeja del sistema ---------------------------------------------

    def _setup_tray(self) -> bool:
        from PySide6.QtWidgets import QSystemTrayIcon, QMenu
        from PySide6.QtGui import QIcon, QPixmap, QPainter, QFont
        from PySide6.QtCore import Qt

        if not QSystemTrayIcon.isSystemTrayAvailable():
            return False

        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        font = QFont()
        font.setPointSize(36)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "\U0001F54A")  # 🕊
        painter.end()

        self._tray = QSystemTrayIcon(QIcon(pixmap), self._qt_app)
        self._tray.setToolTip("Proyecto Palomo")

        menu = QMenu()
        self._action_toggle = menu.addAction("Activar Palomo")
        self._action_toggle.triggered.connect(self.toggle)
        menu.addSeparator()
        menu.addAction("Salir", self._qt_app.quit)

        self._tray.setContextMenu(menu)
        self._tray.show()
        return True

    def _sync_tray(self) -> None:
        if self._tray is None:
            return
        self._action_toggle.setText(
            "Desactivar Palomo" if self.enabled else "Activar Palomo"
        )

    # --- Arranque ---------------------------------------------------------

    def run(self) -> int:
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        has_tray = self._setup_tray()

        if self.config.palomo.get("start_enabled", False):
            self.enable()
        elif not has_tray:
            print(
                "[palomo] Desactivado por defecto y sin bandeja disponible.\n"
                "         Pon \"start_enabled\": true en config/settings.json."
            )
        else:
            print(
                "[palomo] En marcha y DESACTIVADO. Actívalo desde la bandeja "
                "(\U0001F54A) y haz clic en la paloma para su menú."
            )

        return self._qt_app.exec()


def run_app() -> None:
    """Punto de entrada de alto nivel usado por ``main.py``."""
    config = Config.load()
    app = PalomoApp(config)
    sys.exit(app.run())
