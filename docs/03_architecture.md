# 03 · Arquitectura

La v0.1 está organizada en módulos con responsabilidades separadas. La
idea es que sea fácil de mantener y de hacer crecer sin reescribir la
base.

```txt
Proyecto-Palomo/
├── main.py            # Punto de entrada (solo llama a run_app)
├── config/            # Configuración JSON
├── docs/              # Documentación
├── assets/            # Sprites e imágenes
├── tests/             # Tests de lógica pura
└── src/palomo/        # Código fuente
    ├── core/          # Núcleo: config, estados, arranque
    ├── pet/           # Entidad de la pet y matemáticas de movimiento
    ├── movement/      # Sistema de comportamiento de movimiento
    ├── overlay/       # Capa visual (ventana flotante)
    └── interaction/   # Lectura del cursor (sin controlarlo)
```

## Módulos

### `core/` — Núcleo

- **`config.py`**: carga `config/settings.json` con valores por defecto
  seguros (Palomo desactivado, sin clics) y manejo de errores.
- **`state_machine.py`**: valida las transiciones entre estados de la
  pet.
- **`app.py`**: une todo (config + overlay + pet) y arranca el loop de
  PySide6. Mantiene el estado inicial `DISABLED`.

### `pet/` — Entidad y comportamiento

- **`states.py`**: enumeración `PalomoState` (DISABLED, IDLE, ROAMING,
  FOLLOWING_CURSOR, PERCHED) — el estado VISUAL para el sprite.
- **`palomo_pet.py`**: modelo lógico de la pet (posición, estado,
  destino, sprite) y cómo se desplaza suavemente. No lee config ni crea
  ventanas.
- **`movement.py`**: funciones puras de movimiento (dirección, paso,
  easing, punto de parada del follow).
- **`animation_controller.py`**: elige qué sprite mostrar según estado y
  dirección.

### `movement/` — Comportamiento de movimiento

Decide *cómo y cuándo* se mueve la pet (separado de *cómo se desplaza*,
que vive en `pet/`). Todo Python puro, testeable sin GUI.

- **`movement_state.py`**: `MovementState` (IDLE, WANDER, FOLLOW_CURSOR,
  PERCH, SCARED).
- **`movement_config.py`**: `MovementConfig`, todos los parámetros
  ajustables (velocidades, duraciones, probabilidades, márgenes).
- **`screen_bounds.py`**: `ScreenBoundsHelper`, mantiene a la pet dentro
  de la pantalla.
- **`target_selector.py`**: `TargetPointSelector`, destinos de deambular.
- **`perch_zones.py`**: `PerchZoneSelector`, zonas estándar de posado.
- **`movement_controller.py`**: `MovementController`, la máquina de
  comportamiento (ciclos Idle/Wander/Perch, prioridad de follow, scared).

### `overlay/` — Capa visual

- **`overlay_window.py`**: ventana flotante PySide6 (sin bordes, siempre
  encima, transparente, `click_through`). Encapsula el comportamiento
  dependiente del sistema gráfico.
- **`speech_bubble.py`**: burbuja de texto decorativa (base para el
  futuro; no escribe en otras apps).

### `interaction/` — Interacción con el entorno

- **`cursor_tracker.py`**: lee la posición del cursor real (solo lectura).
- **`follow_cursor.py`**: calcula una posición cercana al cursor para
  seguirlo sin taparlo.

### `config/`, `assets/`, `docs/`

- **`config/`**: `settings.json` con la configuración inicial.
- **`assets/`**: sprites 2D de Palomo (ver
  [05_animation_guide.md](05_animation_guide.md)).
- **`docs/`**: esta documentación.

## Principios de diseño

1. **Responsabilidades separadas:** la lógica de la pet no conoce a Qt;
   la ventana no conoce la configuración; la config no conoce la pet.
2. **Imports perezosos de PySide6:** los módulos de lógica pura se pueden
   importar y testear sin entorno gráfico.
3. **Valores por defecto seguros:** si la configuración falla, Palomo
   arranca desactivado y sin clics.

## Dónde irán los módulos futuros

La arquitectura deja sitio reservado, **pero NO implementado** en la
v0.1, para:

- `ai/` → conexión con IA local o externa.
- `vision/` → OCR y análisis de pantalla.
- `writing/` → escritura de texto (con confirmación explícita del
  usuario).
- `highlight/` → resaltado de zonas de la pantalla.

Estos módulos se añadirán como paquetes nuevos dentro de `src/palomo/`
cuando llegue su momento, sin romper la base actual.
