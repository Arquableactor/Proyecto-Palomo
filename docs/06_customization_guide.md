# 06 · Guía de personalización

Casi todo se ajusta desde un único archivo:

```txt
config/settings.json
```

No hace falta tocar código para los ajustes habituales. Tras editarlo,
reinicia la aplicación.

## Resumen de opciones

```json
{
  "palomo": {
    "start_enabled": false,
    "default_state": "disabled",
    "allow_roaming": false,
    "allow_follow_cursor": false,
    "allow_mouse_clicks": false
  },
  "behavior": {
    "movement_speed": 4,
    "follow_cursor_distance": 60,
    "follow_smoothing": 0.2,
    "perch_enabled": true,
    "perch_after_seconds": 20,
    "random_perch_points": true
  },
  "ui": {
    "pet_size": 64,
    "always_on_top": true,
    "click_through": true,
    "opacity": 0.95
  }
}
```

## Qué cambiar y dónde

| Quiero…                                   | Ajusta…                              |
|-------------------------------------------|--------------------------------------|
| Cambiar el **tamaño** de la pet           | `ui.pet_size`                        |
| Cambiar la **velocidad** de movimiento    | `behavior.movement_speed`            |
| Cambiar la **distancia al cursor**        | `behavior.follow_cursor_distance`    |
| Cambiar el **retardo/inercia del follow** | `behavior.follow_smoothing` (0..1)   |
| Cambiar el **tiempo antes de posarse**    | `behavior.perch_after_seconds`       |
| Activar/desactivar **roaming**            | `palomo.allow_roaming`               |
| Activar/desactivar **follow cursor**      | `palomo.allow_follow_cursor`         |
| Que aparezca al iniciar                   | `palomo.start_enabled`               |
| Posado aleatorio vs. cercano              | `behavior.random_perch_points`       |
| Opacidad de la pet                        | `ui.opacity` (0.0 – 1.0)             |
| Mantener siempre encima                   | `ui.always_on_top`                   |

## Opciones de seguridad (no cambiar a la ligera)

- **`palomo.allow_mouse_clicks`**: debe permanecer en `false`. Palomo no
  hace clics en la v0.1.
- **`ui.click_through`**: debe permanecer en `true` para que los clics
  del usuario atraviesen la ventana y no queden bloqueados.

> Si cambias `pet_size`, recuerda usar sprites del mismo tamaño (ver
> [05_animation_guide.md](05_animation_guide.md)).

## Movimiento autónomo (`movement`)

La sección `movement` de `config/settings.json` controla cómo se mueve
Palomo sola:

| Clave                   | Qué hace                                            |
|-------------------------|-----------------------------------------------------|
| `speed_min` / `speed_max` | Rango de velocidad (px/tick) de los desplazamientos. |
| `wander_seconds_min/max`  | Cuánto dura cada periodo de deambular.            |
| `idle_seconds_min/max`    | Cuánto se queda quieta antes de decidir.          |
| `perch_seconds_min/max`   | Cuánto se queda posada.                           |
| `prob_wander`             | Peso para elegir Deambular al salir de Idle.      |
| `prob_perch`              | Peso para elegir Posarse al salir de Idle.        |
| `min_target_distance`     | Distancia mínima para elegir un nuevo destino.    |
| `edge_margin`             | Margen de seguridad para no tocar los bordes.     |
| `scared_speed`            | Velocidad de huida en el estado Scared.           |

> Sube `prob_perch` si quieres que se pose más a menudo, o alarga
> `idle_seconds_*` para que sea más tranquila.

## Cómo se siente el follow cursor

El seguimiento del cursor es **suave, con inercia**: Palomo va a la
misma velocidad que el ratón pero con un pequeño retardo, acelera cuando
está lejos y **frena suavemente** al acercarse, sin parón brusco.

- **`follow_cursor_distance`**: margen (px) que mantiene con el cursor
  para no taparlo. Dentro de ese margen, Palomo descansa.
- **`follow_smoothing`** (0..1): controla el retardo / la inercia.
  - Más **bajo** (p. ej. `0.1`) → más retardo, más "perezoso".
  - Más **alto** (p. ej. `0.4`) → sigue más pegado y reacciona antes.
  - Valor por defecto: `0.2` (unas décimas de segundo de retardo).
