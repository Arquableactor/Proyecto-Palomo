# Sprites de Palomo

Esta carpeta debe contener los sprites 2D de la paloma. Todavía no
existen los PNG definitivos; mientras tanto, el overlay muestra un
placeholder.

## Archivos requeridos

Coloca aquí estos archivos con estos nombres exactos:

| Archivo          | Cuándo se usa                          |
|------------------|----------------------------------------|
| `idle.png`       | En reposo (estados DISABLED / IDLE)    |
| `fly_right.png`  | Volando hacia la derecha               |
| `fly_left.png`   | Volando hacia la izquierda             |
| `fly_up.png`     | Volando hacia arriba                   |
| `fly_down.png`   | Volando hacia abajo                    |
| `perched.png`    | Posada (estado PERCHED)                |

## Recomendaciones

- Tamaño recomendado: **64×64 px** (coincide con `ui.pet_size` en
  `config/settings.json`).
- Formato **PNG con transparencia** (canal alfa), para que el fondo de
  la ventana siga siendo transparente.
- Mantén un estilo coherente entre todos los sprites.

Ver `docs/05_animation_guide.md` para más detalles.
