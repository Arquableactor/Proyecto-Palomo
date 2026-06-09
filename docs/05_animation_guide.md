# 05 · Guía de animación y sprites

## Dónde van los sprites

Todos los sprites de Palomo viven en:

```txt
assets/sprites/palomo/
```

En la v0.1 los PNG definitivos pueden no existir todavía; mientras
tanto, el overlay muestra un placeholder (un emoji de paloma).

## Nombres de archivo

Los nombres son **exactos**. `pet/animation_controller.py` decide qué
sprite toca y `overlay/sprite_loader.py` carga el archivo:

| Archivo          | Se usa cuando…                          | ¿Obligatorio? |
|------------------|------------------------------------------|---------------|
| `idle.png`       | reposo (estados DISABLED / IDLE)         | recomendado   |
| `fly_right.png`  | se mueve hacia la derecha                | recomendado   |
| `fly_left.png`   | se mueve hacia la izquierda              | opcional (espejo de right) |
| `fly_up.png`     | se mueve hacia arriba                    | opcional (respaldo: right) |
| `fly_down.png`   | se mueve hacia abajo                     | opcional (respaldo: right) |
| `perched.png`    | está posada (estado PERCHED)             | opcional (acepta `perchet.png`) |

## Formato: spritesheets (tiras de frames)

Cada PNG es una **tira horizontal de frames cuadrados**. El alto de la
imagen define el tamaño del frame y el ancho determina cuántos frames
hay. Por ejemplo:

- `idle.png` de **128×32** → 4 frames de 32×32.
- `fly_right.png` de **224×32** → 7 frames de 32×32.
- `perched.png` de **128×32** → 4 frames de 32×32.

El cargador (`overlay/sprite_loader.py`) trocea la tira automáticamente y
anima los frames en bucle.

### Sprites que se generan solos

No hace falta dibujar todas las direcciones:

- **`fly_left.png`**: si no existe, se genera **espejando** `fly_right.png`.
- **`fly_up.png` / `fly_down.png`**: si no existen, se usan los frames de
  `fly_right.png` como respaldo.
- **`perched.png`**: también se acepta el nombre `perchet.png`; si falta,
  se usa `idle.png`.

## Tamaño recomendado

- **Frames cuadrados** cuyo lado coincida con `ui.pet_size`
  (por defecto 32 px). Si el frame no mide igual que `pet_size`, se
  escala con vecino-más-cercano para no difuminar el pixel art.
- **PNG con transparencia** (canal alfa) para que el fondo de la ventana
  siga siendo transparente.
- Mismo estilo visual en todos los sprites para que la animación sea
  coherente.

## Cómo cambiar los sprites

1. Crea o edita el PNG con el nombre correspondiente.
2. Colócalo en `assets/sprites/palomo/` (sobrescribe el anterior).
3. Reinicia la aplicación.

No hace falta tocar código: el selector usa nombres fijos.

## Cómo se relacionan con el movimiento

`pet/movement.py` calcula la **dirección** dominante del desplazamiento
(`get_direction` → `right` / `left` / `up` / `down`).

`pet/animation_controller.py` traduce **estado + dirección** en un
sprite:

- en reposo → `idle.png`,
- posada → `perched.png`,
- moviéndose → el `fly_*` que corresponda a la dirección.

Así, al conectar la capa visual con los PNG, la animación seguirá
automáticamente el movimiento de la pet.
