"""Carga y acceso a la configuración de Palomo.

Lee ``config/settings.json`` y ofrece un acceso sencillo a los valores.
Maneja los errores básicos: archivo ausente, JSON inválido o claves
faltantes. Si algo falla, se usan valores por defecto seguros (Palomo
desactivado y sin clics).
"""

import json
from pathlib import Path
from typing import Any, Dict


# Valores por defecto. Son la red de seguridad: si el archivo de
# configuración no existe o está dañado, Palomo arranca DESACTIVADO y
# nunca con clics habilitados.
DEFAULT_CONFIG: Dict[str, Any] = {
    "palomo": {
        "start_enabled": False,
        "default_state": "disabled",
        "allow_roaming": False,
        "allow_follow_cursor": False,
        "allow_mouse_clicks": False,
    },
    "behavior": {
        "movement_speed": 4,
        "follow_cursor_distance": 60,
        "follow_smoothing": 0.2,
        "perch_enabled": True,
        "perch_after_seconds": 20,
        "random_perch_points": True,
    },
    "movement": {
        "speed_min": 3,
        "speed_max": 7,
        "wander_seconds_min": 5,
        "wander_seconds_max": 12,
        "idle_seconds_min": 3,
        "idle_seconds_max": 8,
        "perch_seconds_min": 8,
        "perch_seconds_max": 20,
        "prob_wander": 0.6,
        "prob_perch": 0.4,
        "min_target_distance": 80,
        "edge_margin": 20,
        "scared_speed": 18,
    },
    "ui": {
        "pet_size": 64,
        "always_on_top": True,
        "click_through": True,
        "opacity": 0.95,
    },
}


# Ruta por defecto al settings.json (…/Proyecto-Palomo/config/settings.json).
# config.py está en src/palomo/core/, así que subimos cuatro niveles.
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = _PROJECT_ROOT / "config" / "settings.json"


class ConfigError(Exception):
    """Error al cargar o interpretar la configuración."""


def _merge_defaults(loaded: Dict[str, Any]) -> Dict[str, Any]:
    """Completa las claves faltantes con los valores por defecto."""
    merged: Dict[str, Any] = {}
    for section, defaults in DEFAULT_CONFIG.items():
        section_loaded = loaded.get(section, {})
        if not isinstance(section_loaded, dict):
            section_loaded = {}
        merged[section] = {**defaults, **section_loaded}
    return merged


class Config:
    """Configuración de Palomo cargada en memoria."""

    def __init__(self, data: Dict[str, Any]):
        self._data = data

    @classmethod
    def load(cls, path: Path = DEFAULT_CONFIG_PATH) -> "Config":
        """Carga la configuración desde ``path``.

        Si el archivo no existe o tiene JSON inválido, se registra el
        problema y se usan los valores por defecto seguros.
        """
        path = Path(path)
        if not path.exists():
            print(f"[config] No se encontró {path}. Usando configuración por defecto.")
            return cls(_merge_defaults({}))

        try:
            with path.open("r", encoding="utf-8") as fh:
                raw = json.load(fh)
        except json.JSONDecodeError as exc:
            print(f"[config] JSON inválido en {path}: {exc}. Usando valores por defecto.")
            return cls(_merge_defaults({}))

        if not isinstance(raw, dict):
            print(f"[config] {path} no contiene un objeto JSON. Usando valores por defecto.")
            return cls(_merge_defaults({}))

        return cls(_merge_defaults(raw))

    def section(self, name: str) -> Dict[str, Any]:
        """Devuelve una sección completa (``palomo``, ``behavior``, ``ui``)."""
        return self._data.get(name, {})

    def get(self, section: str, key: str, default: Any = None) -> Any:
        """Devuelve un valor concreto con un default opcional."""
        return self._data.get(section, {}).get(key, default)

    @property
    def palomo(self) -> Dict[str, Any]:
        return self.section("palomo")

    @property
    def behavior(self) -> Dict[str, Any]:
        return self.section("behavior")

    @property
    def ui(self) -> Dict[str, Any]:
        return self.section("ui")
