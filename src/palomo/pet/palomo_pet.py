"""Entidad principal de Palomo.

``PalomoPet`` representa el estado lógico de la mascota: dónde está, en
qué estado se encuentra, hacia dónde se mueve y qué sprite le toca. NO
lee la configuración, NO crea ventanas y NO gestiona permisos: esas
responsabilidades viven en core/ y overlay/. Así la entidad queda
desacoplada y fácil de probar.
"""

from typing import Optional, Tuple

from src.palomo.core.state_machine import StateMachine
from src.palomo.pet.animation_controller import AnimationController
from src.palomo.pet.movement import (
    ease_towards,
    follow_stop_point,
    get_direction,
    has_arrived,
    step_towards,
)
from src.palomo.pet.states import PalomoState


Point = Tuple[float, float]


class PalomoPet:
    """Modelo de la pet: posición, estado, destino y sprite actual."""

    def __init__(
        self,
        x: float = 0.0,
        y: float = 0.0,
        pet_size: int = 64,
        movement_speed: float = 4.0,
    ):
        self.x = x
        self.y = y
        self.pet_size = pet_size
        self.movement_speed = movement_speed

        # Destino actual de movimiento (None = sin destino).
        self.target: Optional[Point] = None
        # Última dirección de movimiento, para elegir el sprite de vuelo.
        self.last_direction: str = "down"
        # Si Palomo se está desplazando ahora mismo (para el sprite).
        self.moving: bool = False

        self._state_machine = StateMachine(PalomoState.DISABLED)
        self._animation = AnimationController()

    # --- Estado -----------------------------------------------------------

    @property
    def state(self) -> PalomoState:
        return self._state_machine.state

    def set_state(self, state: PalomoState) -> bool:
        """Cambia el estado validando la transición. Devuelve si tuvo éxito."""
        return self._state_machine.transition(state)

    @property
    def current_sprite(self) -> str:
        """Sprite que corresponde al estado y dirección actuales."""
        direction = self.last_direction if self.moving else None
        return self._animation.sprite_for(self.state, direction)

    # --- Movimiento -------------------------------------------------------

    @property
    def position(self) -> Point:
        return (self.x, self.y)

    def set_target(self, target: Point) -> None:
        """Define hacia dónde debe moverse Palomo."""
        self.target = target

    def update(self) -> None:
        """Avanza un paso hacia el destino, si lo hay.

        Pensado para llamarse en cada tick del loop (timer de PySide6).
        Mantiene el movimiento suave gracias a ``step_towards``.
        """
        if self.target is None:
            self.moving = False
            return

        dx = self.target[0] - self.x
        dy = self.target[1] - self.y
        self.last_direction = get_direction(dx, dy)

        if has_arrived(self.position, self.target):
            self.x, self.y = self.target
            self.target = None
            self.moving = False
            return

        self.x, self.y = step_towards(self.position, self.target, self.movement_speed)
        self.moving = True

    # --- Acciones de alto nivel ------------------------------------------

    def move_to(self, target: Point) -> None:
        """Inicia un movimiento hacia ``target`` (sin cambiar de estado)."""
        self.set_target(target)

    def perch_at(self, point: Point) -> None:
        """Envía a Palomo a posarse en ``point`` y marca el estado PERCHED."""
        self.set_target(point)
        self.set_state(PalomoState.PERCHED)

    def follow_cursor(self, cursor: Point, margin: float, smoothing: float) -> None:
        """Sigue al cursor con inercia, sin taparlo y sin controlarlo.

        - ``margin``: distancia (px) que se mantiene respecto al cursor;
          dentro de ella Palomo descansa (frenado suave hasta parar).
        - ``smoothing``: factor de suavizado (0..1). Más bajo = más
          retardo / más inercia; más alto = sigue más pegado.

        La velocidad sube y baja sola según lo lejos que esté del margen,
        porque el easing avanza una fracción de la distancia restante.
        """
        if self.state != PalomoState.FOLLOWING_CURSOR:
            self.set_state(PalomoState.FOLLOWING_CURSOR)

        # En modo follow no usamos destino lineal: el movimiento es por
        # easing directo hacia el punto de parada.
        self.target = None

        stop = follow_stop_point(cursor, self.position, margin)
        if stop is None:
            # Dentro del margen: Palomo se queda quieto (parada suave).
            self.moving = False
            return

        self.last_direction = get_direction(stop[0] - self.x, stop[1] - self.y)
        self.x, self.y = ease_towards(self.position, stop, smoothing)
        self.moving = not has_arrived(self.position, stop, tolerance=0.5)
