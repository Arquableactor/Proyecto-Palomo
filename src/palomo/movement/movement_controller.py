"""Controlador de movimiento de Palomo.

Es la máquina de comportamiento: decide en qué estado de movimiento está
la pet, cuánto dura, cuándo cambia y hacia dónde se mueve. Opera sobre un
``PalomoPet`` (que sabe desplazarse suavemente) usando los ayudantes de
límites, destinos y zonas de posado.

Prioridades en cada tick:

1. **Scared/FlyAway** en curso: manda hasta terminar → vuelve a Idle.
2. **FollowCursor** (si el usuario lo activó): sigue el cursor y NO entra
   en movimientos automáticos. Solo sale si se desactiva.
3. **Menú abierto**: pausa el movimiento automático (se queda quieta).
4. **Ciclo autónomo**: Idle ⇄ Wander ⇄ Perch con duraciones aleatorias.

Reglas garantizadas:

* Wander NO es infinito: dura un tiempo aleatorio y vuelve a Idle.
* La pet nunca se sale de la pantalla (salvo la huida explícita de
  Scared, que luego regresa).
* Las transiciones son graduales (sin teletransportes).
"""

from typing import Optional, Tuple

from src.palomo.movement.movement_config import MovementConfig
from src.palomo.movement.movement_state import MovementState
from src.palomo.movement.perch_zones import PerchZoneSelector
from src.palomo.movement.screen_bounds import ScreenBoundsHelper
from src.palomo.movement.target_selector import TargetPointSelector
from src.palomo.pet.palomo_pet import PalomoPet
from src.palomo.pet.states import PalomoState


Point = Tuple[int, int]


# Mapeo del estado de movimiento al estado visual (para el sprite).
_VISUAL_STATE = {
    MovementState.IDLE: PalomoState.IDLE,
    MovementState.WANDER: PalomoState.ROAMING,
    MovementState.FOLLOW_CURSOR: PalomoState.FOLLOWING_CURSOR,
    MovementState.PERCH: PalomoState.PERCHED,
    MovementState.SCARED: PalomoState.ROAMING,
}


class MovementController:
    """Conduce a la pet según un ciclo natural de estados de movimiento."""

    def __init__(
        self,
        pet: PalomoPet,
        bounds: ScreenBoundsHelper,
        targets: TargetPointSelector,
        perches: PerchZoneSelector,
        config: MovementConfig,
        rng,
    ):
        self.pet = pet
        self.bounds = bounds
        self.targets = targets
        self.perches = perches
        self.config = config
        self.rng = rng

        self.state = MovementState.IDLE
        self.follow_enabled = False
        self.menu_open = False

        # Temporización del estado actual.
        self._elapsed = 0.0
        self._duration = 0.0

        # Subfase para Perch y Scared (volando hacia / ya en destino).
        self._landed = False
        self._scare_phase = "flee"  # "flee" -> "return"

        self._enter_idle()

    # --- API pública ------------------------------------------------------

    def set_follow(self, enabled: bool) -> None:
        """Activa o desactiva el modo seguir-cursor (prioritario)."""
        self.follow_enabled = enabled
        if enabled:
            self._enter_follow()
        else:
            self._enter_idle()

    def request(self, state: MovementState) -> None:
        """Cambia manualmente de comportamiento (desde el menú)."""
        if state == MovementState.FOLLOW_CURSOR:
            self.set_follow(True)
            return

        # Cualquier otra acción manual desactiva el follow.
        self.follow_enabled = False
        if state == MovementState.WANDER:
            self._enter_wander()
        elif state == MovementState.PERCH:
            self._enter_perch()
        elif state == MovementState.SCARED:
            self._enter_scared()
        else:
            self._enter_idle()

    def scare(self) -> None:
        """Espanta a la paloma (huye y luego regresa)."""
        self._enter_scared()

    def reset_to_idle(self) -> None:
        """Reinicia el ciclo en Idle (p. ej. al activar la pet)."""
        self.follow_enabled = False
        self._enter_idle()

    # --- Bucle principal --------------------------------------------------

    def update(self, dt: float, cursor: Optional[Point] = None) -> None:
        """Avanza el comportamiento ``dt`` segundos."""
        # 1. Scared manda hasta terminar.
        if self.state == MovementState.SCARED:
            self._update_scared()
            return

        # 2. FollowCursor tiene prioridad sobre lo automático.
        if self.follow_enabled:
            if self.state != MovementState.FOLLOW_CURSOR:
                self._enter_follow()
            self._update_follow(cursor)
            return

        # 3. Menú abierto: pausa el movimiento automático.
        if self.menu_open:
            self._hold()
            return

        # 4. Ciclo autónomo.
        self._elapsed += dt
        if self.state == MovementState.WANDER:
            self._update_wander()
        elif self.state == MovementState.PERCH:
            self._update_perch()
        else:
            self._update_idle()

    # --- Entradas de estado ----------------------------------------------

    def _enter_idle(self) -> None:
        self.state = MovementState.IDLE
        self._elapsed = 0.0
        self._duration = self.rng.uniform(
            self.config.idle_seconds_min, self.config.idle_seconds_max
        )
        self.pet.set_target(None)
        self.pet.moving = False
        self.pet.set_state(PalomoState.IDLE)

    def _enter_wander(self) -> None:
        self.state = MovementState.WANDER
        self._elapsed = 0.0
        self._duration = self.rng.uniform(
            self.config.wander_seconds_min, self.config.wander_seconds_max
        )
        self.pet.set_state(PalomoState.ROAMING)
        self._pick_wander_target()

    def _enter_perch(self) -> None:
        self.state = MovementState.PERCH
        self._elapsed = 0.0
        self._landed = False
        self.pet.movement_speed = self._random_speed()
        self.pet.set_state(PalomoState.ROAMING)  # vuela hacia la zona
        self.pet.move_to(self.perches.next_zone())

    def _enter_follow(self) -> None:
        self.state = MovementState.FOLLOW_CURSOR
        self.pet.set_state(PalomoState.FOLLOWING_CURSOR)

    def _enter_scared(self) -> None:
        self.state = MovementState.SCARED
        self._scare_phase = "flee"
        self.pet.movement_speed = self.config.scared_speed
        self.pet.set_state(PalomoState.ROAMING)
        # Huye hacia arriba, fuera de la pantalla.
        self.pet.move_to(self.bounds.offscreen_escape_point(self.pet.x))

    # --- Actualizaciones de estado ---------------------------------------

    def _update_idle(self) -> None:
        self.pet.moving = False
        if self._elapsed >= self._duration:
            self._choose_next_auto()

    def _update_wander(self) -> None:
        self.pet.update()
        self._clamp_pet()
        # Al llegar a un punto, elige otro para seguir deambulando...
        if self.pet.target is None:
            self._pick_wander_target()
        # ...pero solo hasta que se agote el tiempo de Wander.
        if self._elapsed >= self._duration:
            self._enter_idle()

    def _update_perch(self) -> None:
        if not self._landed:
            self.pet.update()
            self._clamp_pet()
            if self.pet.target is None:  # aterrizó
                self._landed = True
                self._elapsed = 0.0
                self._duration = self.rng.uniform(
                    self.config.perch_seconds_min, self.config.perch_seconds_max
                )
                self.pet.set_state(PalomoState.PERCHED)
                self.pet.moving = False
            return
        # Ya posada: espera su tiempo y vuelve a Idle.
        if self._elapsed >= self._duration:
            self._enter_idle()

    def _update_follow(self, cursor: Optional[Point]) -> None:
        if cursor is None:
            return
        self.pet.follow_cursor(
            cursor, self.config.follow_distance, self.config.follow_smoothing
        )
        self._clamp_pet()

    def _update_scared(self) -> None:
        self.pet.update()
        if self._scare_phase == "flee":
            # No recortamos: puede salir de pantalla al huir.
            if self.pet.target is None:
                # Regresa a un punto seguro dentro de la pantalla.
                self._scare_phase = "return"
                self.pet.move_to(self.bounds.random_point(self.rng))
        else:  # "return"
            self._clamp_pet()
            if self.pet.target is None:
                self._enter_idle()

    def _hold(self) -> None:
        """Pausa: se queda quieta sin iniciar movimientos automáticos."""
        self.pet.set_target(None)
        self.pet.moving = False

    # --- Ayudas internas --------------------------------------------------

    def _choose_next_auto(self) -> None:
        """Decide el siguiente comportamiento autónomo tras Idle."""
        total = self.config.prob_wander + self.config.prob_perch
        if total <= 0:
            self._enter_idle()
            return
        roll = self.rng.uniform(0, total)
        if roll < self.config.prob_wander:
            self._enter_wander()
        else:
            self._enter_perch()

    def _pick_wander_target(self) -> None:
        self.pet.movement_speed = self._random_speed()
        self.pet.move_to(self.targets.next_point(self.pet.position))

    def _random_speed(self) -> float:
        return self.rng.uniform(self.config.speed_min, self.config.speed_max)

    def _clamp_pet(self) -> None:
        self.pet.x, self.pet.y = self.bounds.clamp(self.pet.x, self.pet.y)

    @property
    def visual_state(self) -> PalomoState:
        """Estado visual equivalente, para elegir el sprite."""
        return _VISUAL_STATE.get(self.state, PalomoState.IDLE)
