# 07 · Mapa del código

Qué hace cada archivo importante de la v0.1.

## Raíz

| Archivo            | Responsabilidad                                       |
|--------------------|-------------------------------------------------------|
| `main.py`          | Punto de entrada. Solo llama a `run_app()`.           |
| `requirements.txt` | Dependencias (v0.1: solo `PySide6`).                  |
| `config/settings.json` | Configuración inicial editable por el usuario.    |

## `src/palomo/core/`

| Archivo             | Responsabilidad                                      |
|---------------------|------------------------------------------------------|
| `config.py`         | Carga `settings.json`; defaults seguros; errores.    |
| `state_machine.py`  | Valida transiciones entre estados de la pet.         |
| `app.py`            | Une config + overlay + pet; arranca el loop de Qt.   |

## `src/palomo/pet/`

| Archivo                  | Responsabilidad                                 |
|--------------------------|-------------------------------------------------|
| `states.py`              | Enum `PalomoState` (estado visual para el sprite). |
| `palomo_pet.py`          | Modelo lógico: posición, estado, destino, sprite y desplazamiento. |
| `movement.py`            | Funciones puras: dirección, paso, easing, parada. |
| `animation_controller.py`| Elige el sprite según estado y dirección.       |

## `src/palomo/movement/`

| Archivo                  | Responsabilidad                                 |
|--------------------------|-------------------------------------------------|
| `movement_state.py`      | Enum `MovementState` (idle/wander/follow/perch/scared). |
| `movement_config.py`     | `MovementConfig`: todos los parámetros ajustables. |
| `screen_bounds.py`       | `ScreenBoundsHelper`: mantiene a la pet en pantalla. |
| `target_selector.py`     | `TargetPointSelector`: destinos de deambular.   |
| `perch_zones.py`         | `PerchZoneSelector`: zonas estándar de posado.  |
| `movement_controller.py` | `MovementController`: ciclos, duraciones y prioridades. |

## `src/palomo/overlay/`

| Archivo             | Responsabilidad                                      |
|---------------------|------------------------------------------------------|
| `overlay_window.py` | Ventana flotante PySide6 animada; emite `clicked` para el menú. |
| `sprite_loader.py`  | Trocea los spritesheets en frames (flip y respaldos).|
| `speech_bubble.py`  | Burbuja de texto decorativa (base para el futuro).   |

## `src/palomo/interaction/`

| Archivo            | Responsabilidad                                       |
|--------------------|-------------------------------------------------------|
| `cursor_tracker.py`| Lee la posición del cursor real (solo lectura).       |
| `follow_cursor.py` | Calcula un destino cercano al cursor para seguirlo.   |

## `assets/` y `tests/`

| Ruta                          | Contenido                                  |
|-------------------------------|--------------------------------------------|
| `assets/sprites/palomo/`      | Sprites PNG de la pet (+ README de guía).  |
| `tests/test_basics.py`        | Tests de la lógica pura (sin GUI).         |

## Flujo de arranque

```txt
main.py
  └─ run_app()                         (core/app.py)
       ├─ Config.load()                (core/config.py)
       ├─ PalomoApp(config)
       │    ├─ OverlayWindow(ui)       (overlay/overlay_window.py)
       │    └─ PalomoPet(...)          (pet/palomo_pet.py)
       └─ app.run()
            └─ si start_enabled → enable(); si no → permanece oculto
```
