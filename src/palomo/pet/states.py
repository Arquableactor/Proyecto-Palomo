"""Estados básicos de Palomo.

En este proyecto Palomo NO "duerme": Palomo se posa (PERCHED).
Por eso no existe un estado SLEEPING.
"""

from enum import Enum


class PalomoState(Enum):
    """Estados posibles de la pet en la v0.1."""

    DISABLED = "disabled"
    IDLE = "idle"
    ROAMING = "roaming"
    FOLLOWING_CURSOR = "following_cursor"
    PERCHED = "perched"
