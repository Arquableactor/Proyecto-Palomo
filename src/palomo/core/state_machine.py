"""Máquina de estados de Palomo.

Centraliza qué transiciones entre estados están permitidas. Mantenerla
simple en la v0.1: solo valida y notifica cambios de estado. La lógica
visual o de movimiento vive en otros módulos.
"""

from typing import Callable, Optional

from src.palomo.pet.states import PalomoState


# Estados "activos" (Palomo está en marcha). Entre ellos se puede pasar
# libremente: la autoridad real del comportamiento es MovementController.
_ACTIVE_STATES = {
    PalomoState.IDLE,
    PalomoState.ROAMING,
    PalomoState.FOLLOWING_CURSOR,
    PalomoState.PERCHED,
}

# Transiciones permitidas. La única regla dura es que desde DISABLED solo
# se puede entrar a IDLE (Palomo debe "activarse" primero).
_ALLOWED_TRANSITIONS = {
    PalomoState.DISABLED: {PalomoState.IDLE},
    **{
        state: (_ACTIVE_STATES | {PalomoState.DISABLED}) - {state}
        for state in _ACTIVE_STATES
    },
}


class StateMachine:
    """Valida transiciones entre estados de Palomo."""

    def __init__(self, initial_state: PalomoState = PalomoState.DISABLED):
        self._state = initial_state
        # Callback opcional que se llama tras cada cambio de estado.
        self.on_change: Optional[Callable[[PalomoState, PalomoState], None]] = None

    @property
    def state(self) -> PalomoState:
        return self._state

    def can_transition(self, target: PalomoState) -> bool:
        """Indica si se puede pasar del estado actual a ``target``."""
        return target in _ALLOWED_TRANSITIONS.get(self._state, set())

    def transition(self, target: PalomoState) -> bool:
        """Intenta cambiar al estado ``target``.

        Devuelve ``True`` si el cambio se realizó, ``False`` si la
        transición no estaba permitida.
        """
        if not self.can_transition(target):
            return False

        previous = self._state
        self._state = target
        if self.on_change is not None:
            self.on_change(previous, target)
        return True
