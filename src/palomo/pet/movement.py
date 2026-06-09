"""Movimiento suave de Palomo.

Funciones puras para calcular dirección y dar pequeños pasos hacia un
destino, evitando saltos bruscos. No dependen de PySide6 ni del estado
de la pet, así son fáciles de probar.
"""

import math
from typing import Optional, Tuple


def get_direction(dx: float, dy: float) -> str:
    """Devuelve la dirección dominante de un desplazamiento.

    Se usa para elegir el sprite de vuelo correcto:
    ``right`` / ``left`` / ``up`` / ``down``.
    """
    if abs(dx) > abs(dy):
        return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    """Distancia euclídea entre dos puntos."""
    return math.hypot(x2 - x1, y2 - y1)


def step_towards(
    current: Tuple[float, float],
    target: Tuple[float, float],
    speed: float,
) -> Tuple[float, float]:
    """Calcula la siguiente posición avanzando ``speed`` px hacia ``target``.

    Si la distancia restante es menor que ``speed``, se devuelve
    directamente ``target`` para no pasarse de largo (evita el temblor).
    """
    cx, cy = current
    tx, ty = target
    dx, dy = tx - cx, ty - cy
    dist = math.hypot(dx, dy)

    if dist <= speed or dist == 0:
        return target

    ratio = speed / dist
    return cx + dx * ratio, cy + dy * ratio


def has_arrived(
    current: Tuple[float, float],
    target: Tuple[float, float],
    tolerance: float = 1.0,
) -> bool:
    """Indica si ``current`` ya está suficientemente cerca de ``target``."""
    return distance(current[0], current[1], target[0], target[1]) <= tolerance


def ease_towards(
    current: Tuple[float, float],
    target: Tuple[float, float],
    factor: float,
) -> Tuple[float, float]:
    """Mueve ``current`` hacia ``target`` con suavizado exponencial.

    En cada llamada avanza una fracción ``factor`` (0..1) de la distancia
    que falta. Esto produce un movimiento con inercia: rápido cuando está
    lejos y cada vez más lento al acercarse (frenado suave, sin parón
    brusco). Con una entrada que se mueve a velocidad constante, la
    salida acaba moviéndose a esa misma velocidad con un pequeño retardo.
    """
    factor = max(0.0, min(1.0, factor))
    cx, cy = current
    tx, ty = target
    return cx + (tx - cx) * factor, cy + (ty - cy) * factor


def follow_stop_point(
    cursor: Tuple[float, float],
    follower: Tuple[float, float],
    margin: float,
) -> Optional[Tuple[float, float]]:
    """Punto donde debe detenerse el seguidor para no tapar el cursor.

    Devuelve el punto situado a ``margin`` px del ``cursor``, sobre la
    línea que une el cursor con el ``follower`` (es decir, en el lado por
    el que se acerca, no siempre en diagonal). Si el seguidor ya está
    dentro del margen, devuelve ``None`` (no hace falta moverse).
    """
    fx, fy = follower
    cx, cy = cursor
    dx, dy = fx - cx, fy - cy
    dist = math.hypot(dx, dy)
    if dist <= margin or dist == 0:
        return None
    ratio = margin / dist
    return cx + dx * ratio, cy + dy * ratio
