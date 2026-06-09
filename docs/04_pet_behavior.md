# 04 · Comportamiento de la pet

Palomo se modela con una **máquina de estados** simple. Cada estado
describe qué está haciendo la pet en ese momento.

## Estados (`PalomoState`)

### DISABLED

Estado inicial y por defecto. Palomo está **desactivado**: no se muestra
ni se mueve. Es el estado seguro al que siempre se puede volver.

### IDLE

Palomo está **activo pero en reposo**, quieto en su sitio mostrando el
sprite `idle.png`. Desde aquí puede pasar a deambular, seguir el cursor
o posarse.

### ROAMING

Palomo **deambula** suavemente por la pantalla. Opcional, controlado por
`allow_roaming`. Usa los sprites de vuelo según la dirección.

### FOLLOWING_CURSOR

Palomo **sigue el cursor real** manteniendo una distancia para no
taparlo. Opcional, controlado por `allow_follow_cursor`. **Solo observa
el cursor; nunca lo controla ni hace clics.**

### PERCHED

Palomo se **posa** en una de varias zonas estándar de la pantalla.

> En este proyecto Palomo **no duerme**: Palomo se posa. Por eso **no
> existe un estado SLEEPING**.

## Transiciones permitidas

```txt
DISABLED         → IDLE
IDLE             → DISABLED, ROAMING, FOLLOWING_CURSOR, PERCHED
ROAMING          → IDLE, PERCHED, FOLLOWING_CURSOR, DISABLED
FOLLOWING_CURSOR → IDLE, PERCHED, DISABLED
PERCHED          → IDLE, ROAMING, FOLLOWING_CURSOR, DISABLED
```

La validación vive en `core/state_machine.py`. Una transición no
permitida simplemente no ocurre (devuelve `False`).

## Sistema de movimiento (`movement/`)

El comportamiento de movimiento lo gobierna `MovementController`, que usa
sus propios estados (`MovementState`): **IDLE, WANDER, FOLLOW_CURSOR,
PERCH, SCARED**. Estos se mapean a `PalomoState` solo para elegir el
sprite.

### Ciclos naturales (movimiento autónomo)

Palomo se mueve **sola**, sin depender del menú, alternando de forma
natural:

```txt
Idle → Wander → Idle → Perch → Idle → Wander → ...
```

- **Wander no es infinito:** deambula un tiempo **aleatorio**
  (por defecto 5–12 s) y vuelve a Idle.
- **Idle** es el estado base: se queda quieta un rato (3–8 s) y luego
  decide su siguiente acción según las probabilidades configuradas.
- **Perch:** vuela a una zona y se queda posada un tiempo (8–20 s).

### Prioridad de FollowCursor

Si el usuario activa *Seguir el cursor*, Palomo **no entra** en Wander,
Perch ni Idle automáticos. Solo sale de ese modo si el usuario lo
desactiva o elige otra acción.

### Scared / FlyAway

Se puede activar desde el menú ("Asustarse") o por un evento interno.
Palomo vuela **rápido** fuera de la pantalla y luego **regresa** a una
zona segura, terminando en Idle. No se queda fuera para siempre.

### Pausa por menú

Mientras el menú de interacción está abierto, Palomo **no inicia**
movimientos automáticos: se queda quieta hasta que se cierra.

## Posado en varias zonas estándar

`movement/perch_zones.py` (`PerchZoneSelector`) define varias **zonas
estándar** y evita repetir la última:

- esquinas (las cuatro),
- bordes superior e inferior (centro y cuartos),
- laterales izquierdo y derecho.

> En la v0.1 **no detectamos ventanas reales** del sistema. Estas zonas
> son posiciones calculadas a partir del tamaño de la pantalla, siempre
> dentro de un margen de seguridad para no tocar los bordes.
