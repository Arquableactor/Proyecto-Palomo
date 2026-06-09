"""Selección de sprite según estado y dirección de movimiento.

En la v0.1 el controlador de animación es deliberadamente simple: dado
un estado y/o una dirección, decide qué archivo de sprite mostrar. No
carga imágenes ni gestiona frames; eso lo hará la capa overlay cuando
existan los PNG. Aquí solo vive la lógica de "qué sprite toca".
"""

from typing import Optional

from src.palomo.pet.states import PalomoState


# Nombres de archivo esperados en assets/sprites/palomo/.
SPRITE_IDLE = "idle.png"
SPRITE_PERCHED = "perched.png"
SPRITE_FLY_RIGHT = "fly_right.png"
SPRITE_FLY_LEFT = "fly_left.png"
SPRITE_FLY_UP = "fly_up.png"
SPRITE_FLY_DOWN = "fly_down.png"


_DIRECTION_SPRITES = {
    "right": SPRITE_FLY_RIGHT,
    "left": SPRITE_FLY_LEFT,
    "up": SPRITE_FLY_UP,
    "down": SPRITE_FLY_DOWN,
}


class AnimationController:
    """Decide qué sprite corresponde al estado/dirección actuales."""

    def __init__(self) -> None:
        self.current_sprite: str = SPRITE_IDLE

    def sprite_for(self, state: PalomoState, direction: Optional[str] = None) -> str:
        """Devuelve el nombre de archivo de sprite para el estado dado.

        Si la pet está en movimiento (ROAMING o FOLLOWING_CURSOR) y se
        indica una ``direction``, se usa el sprite de vuelo
        correspondiente. En reposo se usa idle; posada, perched.
        """
        if state == PalomoState.PERCHED:
            sprite = SPRITE_PERCHED
        elif state in (PalomoState.ROAMING, PalomoState.FOLLOWING_CURSOR) and direction:
            sprite = _DIRECTION_SPRITES.get(direction, SPRITE_IDLE)
        else:
            # DISABLED e IDLE comparten el sprite en reposo.
            sprite = SPRITE_IDLE

        self.current_sprite = sprite
        return sprite
