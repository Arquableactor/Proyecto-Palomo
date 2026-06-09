"""Carga y troceado de los spritesheets de Palomo.

Los sprites son **tiras horizontales** de frames cuadrados (del alto de
la imagen). Este cargador:

* trocea cada hoja en sus frames,
* genera ``fly_left`` espejando ``fly_right`` cuando no hay sprite propio,
* usa respaldos razonables si falta una hoja (p. ej. up/down → fly_right,
  perched → perchet/idle),
* escala los frames al tamaño de la pet si hace falta (sin difuminar,
  para conservar el pixel art),
* cachea los frames ya procesados.

Vive en la capa overlay porque depende de Qt (``QPixmap``).
"""

from pathlib import Path
from typing import Dict, List, Tuple

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QTransform


# Para cada "sprite lógico" (el nombre que devuelve AnimationController),
# lista de archivos candidatos (se usa el primero que exista) y si hay que
# espejarlo horizontalmente.
_SHEETS: Dict[str, Tuple[List[str], bool]] = {
    "idle.png": (["idle.png"], False),
    "fly_right.png": (["fly_right.png"], False),
    "fly_left.png": (["fly_left.png", "fly_right.png"], True),
    "fly_up.png": (["fly_up.png", "fly_right.png"], False),
    "fly_down.png": (["fly_down.png", "fly_right.png"], False),
    "perched.png": (["perched.png", "perchet.png", "idle.png"], False),
}


class SpriteLoader:
    """Devuelve la lista de frames (``QPixmap``) de cada sprite lógico."""

    def __init__(self, sprites_dir: Path, pet_size: int):
        self.dir = Path(sprites_dir)
        self.pet_size = pet_size
        self._cache: Dict[str, List[QPixmap]] = {}

    def frames_for(self, sprite_name: str) -> List[QPixmap]:
        """Frames de ``sprite_name`` (p. ej. ``"fly_right.png"``).

        Devuelve una lista vacía si no se encuentra ninguna hoja válida;
        en ese caso el overlay muestra su placeholder.
        """
        if sprite_name in self._cache:
            return self._cache[sprite_name]

        candidates, flip = _SHEETS.get(sprite_name, (["idle.png"], False))
        frames = self._load_first_available(candidates, flip)
        self._cache[sprite_name] = frames
        return frames

    def has_any_sprites(self) -> bool:
        """Indica si hay al menos un PNG de sprite en la carpeta."""
        return any(self.dir.glob("*.png"))

    # --- internos ---------------------------------------------------------

    def _load_first_available(self, candidates: List[str], flip: bool) -> List[QPixmap]:
        for name in candidates:
            path = self.dir / name
            if path.exists():
                frames = self._slice(path, flip)
                if frames:
                    return frames
        return []

    def _slice(self, path: Path, flip: bool) -> List[QPixmap]:
        sheet = QPixmap(str(path))
        if sheet.isNull() or sheet.height() == 0:
            return []

        frame_h = sheet.height()
        frame_w = frame_h  # frames cuadrados
        count = max(1, sheet.width() // frame_w)

        frames: List[QPixmap] = []
        for i in range(count):
            frame = sheet.copy(i * frame_w, 0, frame_w, frame_h)
            if flip:
                frame = frame.transformed(QTransform().scale(-1, 1))
            if frame_w != self.pet_size:
                frame = frame.scaled(
                    self.pet_size,
                    self.pet_size,
                    Qt.IgnoreAspectRatio,
                    Qt.FastTransformation,  # nearest-neighbor: pixel art nítido
                )
            frames.append(frame)
        return frames
