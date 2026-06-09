"""Estilo del menú de interacción de Palomo.

Mantiene la *presentación* del menú separada de la lógica (que vive en
``core/app.py``). Aquí solo se crea un ``QMenu`` ya tematizado: esquinas
redondeadas, fondo oscuro translúcido, hover con acento y un pequeño
título. La app se limita a añadirle las acciones.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMenu


# Hoja de estilo (QSS) del menú. Look oscuro y moderno.
_MENU_QSS = """
QMenu {
    background-color: rgba(34, 36, 41, 240);
    color: #e8e8ea;
    border: 1px solid rgba(255, 255, 255, 28);
    border-radius: 12px;
    padding: 8px 6px;
    font-size: 13px;
}
QMenu::item {
    padding: 8px 22px 8px 16px;
    margin: 2px 6px;
    border-radius: 8px;
}
QMenu::item:selected {
    background-color: #4a6cf7;
    color: #ffffff;
}
QMenu::item:checked {
    color: #7aa2ff;
    font-weight: bold;
}
QMenu::item:disabled {
    color: rgba(232, 232, 234, 120);
    font-weight: bold;
    padding-top: 4px;
    padding-bottom: 6px;
}
QMenu::indicator {
    width: 0px;
    height: 0px;
}
QMenu::separator {
    height: 1px;
    background: rgba(255, 255, 255, 28);
    margin: 6px 10px;
}
"""


def create_styled_menu(parent=None) -> QMenu:
    """Devuelve un ``QMenu`` vacío ya tematizado (sin acciones)."""
    menu = QMenu(parent)
    menu.setStyleSheet(_MENU_QSS)
    # Fondo translúcido + sin borde del sistema para que el borde
    # redondeado del QSS se vea limpio.
    menu.setWindowFlags(menu.windowFlags() | Qt.FramelessWindowHint)
    menu.setAttribute(Qt.WA_TranslucentBackground)
    return menu


def add_title(menu: QMenu, text: str) -> None:
    """Añade un encabezado no seleccionable al menú."""
    title = menu.addAction(text)
    title.setEnabled(False)
