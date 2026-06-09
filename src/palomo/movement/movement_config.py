"""Parámetros ajustables del sistema de movimiento.

Centraliza TODO lo configurable del movimiento en un solo objeto, que se
construye a partir de ``config/settings.json`` (sección ``movement`` más
algunos valores compartidos de ``behavior``).
"""

from dataclasses import dataclass


@dataclass
class MovementConfig:
    """Todos los números que dan forma al comportamiento de movimiento."""

    # Velocidades (px por tick) para los desplazamientos no-follow.
    speed_min: float = 3.0
    speed_max: float = 7.0

    # Duración (segundos) de cada estado autónomo: mínimo y máximo.
    wander_seconds_min: float = 5.0
    wander_seconds_max: float = 12.0
    idle_seconds_min: float = 3.0
    idle_seconds_max: float = 8.0
    perch_seconds_min: float = 8.0
    perch_seconds_max: float = 20.0

    # Probabilidades relativas de elegir cada acción al salir de Idle.
    prob_wander: float = 0.6
    prob_perch: float = 0.4

    # Selección de destinos.
    min_target_distance: float = 80.0   # un nuevo punto debe estar al menos así de lejos
    edge_margin: int = 20               # margen de seguridad con los bordes

    # Follow cursor.
    follow_distance: float = 40.0       # margen que mantiene con el cursor
    follow_smoothing: float = 0.2       # inercia (0..1)

    # Scared / FlyAway.
    scared_speed: float = 18.0          # velocidad de huida (rápida)

    @classmethod
    def from_config(cls, config) -> "MovementConfig":
        """Construye la configuración leyendo un objeto ``Config``.

        Toma la sección ``movement`` (con defaults) y comparte algunos
        valores con ``behavior`` para no duplicarlos.
        """
        m = config.section("movement")
        behavior = config.behavior
        defaults = cls()

        def val(key, fallback):
            value = m.get(key, fallback)
            return value if value is not None else fallback

        return cls(
            speed_min=val("speed_min", behavior.get("movement_speed", defaults.speed_min)),
            speed_max=val("speed_max", max(
                behavior.get("movement_speed", defaults.speed_max), defaults.speed_max
            )),
            wander_seconds_min=val("wander_seconds_min", defaults.wander_seconds_min),
            wander_seconds_max=val("wander_seconds_max", defaults.wander_seconds_max),
            idle_seconds_min=val("idle_seconds_min", defaults.idle_seconds_min),
            idle_seconds_max=val("idle_seconds_max", defaults.idle_seconds_max),
            perch_seconds_min=val("perch_seconds_min", defaults.perch_seconds_min),
            perch_seconds_max=val("perch_seconds_max", defaults.perch_seconds_max),
            prob_wander=val("prob_wander", defaults.prob_wander),
            prob_perch=val("prob_perch", defaults.prob_perch),
            min_target_distance=val("min_target_distance", defaults.min_target_distance),
            edge_margin=val("edge_margin", defaults.edge_margin),
            follow_distance=behavior.get("follow_cursor_distance", defaults.follow_distance),
            follow_smoothing=behavior.get("follow_smoothing", defaults.follow_smoothing),
            scared_speed=val("scared_speed", defaults.scared_speed),
        )
