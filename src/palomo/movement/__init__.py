"""Sistema de movimiento de Palomo.

Separa la lógica de "cómo y cuándo se mueve" en piezas con una sola
responsabilidad cada una:

* ``MovementState``     — los estados de movimiento.
* ``MovementConfig``    — todos los parámetros ajustables.
* ``ScreenBoundsHelper``— mantiene a la pet dentro de la pantalla.
* ``TargetPointSelector``— elige destinos de deambular.
* ``PerchZoneSelector`` — elige zonas de posado.
* ``MovementController``— la máquina de comportamiento (Idle / Wander /
  FollowCursor / Perch / Scared) con duraciones y ciclos naturales.

Todo el paquete es Python puro (sin Qt), así que se puede probar sin
entorno gráfico.
"""

from src.palomo.movement.movement_config import MovementConfig
from src.palomo.movement.movement_controller import MovementController
from src.palomo.movement.movement_state import MovementState
from src.palomo.movement.perch_zones import PerchZoneSelector
from src.palomo.movement.screen_bounds import ScreenBoundsHelper
from src.palomo.movement.target_selector import TargetPointSelector

__all__ = [
    "MovementConfig",
    "MovementController",
    "MovementState",
    "PerchZoneSelector",
    "ScreenBoundsHelper",
    "TargetPointSelector",
]
