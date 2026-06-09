"""Ayudante de límites de pantalla.

Garantiza que Palomo no se salga de la zona visible. Define un área
"segura" (la pantalla menos un margen y el tamaño de la pet) y ofrece
operaciones para mantener cualquier posición dentro de ella.
"""

from typing import Tuple


Point = Tuple[int, int]


class ScreenBoundsHelper:
    """Recorta posiciones y genera puntos dentro del área segura."""

    def __init__(self, width: int, height: int, pet_size: int, margin: int = 20):
        self.width = width
        self.height = height
        self.pet_size = pet_size
        self.margin = margin

    @property
    def min_x(self) -> int:
        return self.margin

    @property
    def min_y(self) -> int:
        return self.margin

    @property
    def max_x(self) -> int:
        return max(self.margin, self.width - self.pet_size - self.margin)

    @property
    def max_y(self) -> int:
        return max(self.margin, self.height - self.pet_size - self.margin)

    def clamp(self, x: float, y: float) -> Point:
        """Devuelve ``(x, y)`` recortado al área segura."""
        cx = min(max(x, self.min_x), self.max_x)
        cy = min(max(y, self.min_y), self.max_y)
        return int(cx), int(cy)

    def is_within(self, x: float, y: float) -> bool:
        """Indica si la posición está dentro del área segura."""
        return self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y

    def random_point(self, rng) -> Point:
        """Un punto aleatorio dentro del área segura."""
        x = rng.randint(self.min_x, self.max_x)
        y = rng.randint(self.min_y, self.max_y)
        return x, y

    def offscreen_escape_point(self, x: float) -> Point:
        """Un punto por encima del borde superior, para 'salir' al asustarse."""
        cx = min(max(int(x), self.min_x), self.max_x)
        return cx, -self.pet_size - 40
