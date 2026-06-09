"""Estados del sistema de movimiento de Palomo.

Son distintos (y más finos) que ``PalomoState``: describen el
COMPORTAMIENTO de movimiento, no el estado visual general. El controlador
los mapea a ``PalomoState`` para elegir el sprite.
"""

from enum import Enum


class MovementState(Enum):
    """Comportamientos de movimiento posibles."""

    IDLE = "idle"               # quieta, animación pasiva
    WANDER = "wander"           # deambula un tiempo limitado
    FOLLOW_CURSOR = "follow"    # sigue el cursor (prioridad)
    PERCH = "perch"             # se posa en una zona estándar
    SCARED = "scared"           # se espanta y vuela a una zona segura
