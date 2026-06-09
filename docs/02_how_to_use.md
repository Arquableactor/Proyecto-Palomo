# 02 · Cómo usar Palomo

## Palomo inicia DESACTIVADO

Por seguridad y para no molestar, Palomo **arranca desactivado**. Al
ejecutar `python main.py` no aparece nada hasta que se active.

Esto está controlado por `config/settings.json`:

```json
"palomo": {
  "start_enabled": false,
  "default_state": "disabled"
}
```

## Cómo se activa

Al ejecutar `python main.py`, Palomo arranca **desactivado** y coloca un
icono de paloma (🕊) en la **bandeja del sistema**. Desde ahí:

1. **Activar / Desactivar Palomo:** clic en el icono de la bandeja →
   *Activar Palomo*. Vuelve a desactivarse con *Desactivar Palomo*.
2. **Salir:** desde el mismo menú de la bandeja.

Formas alternativas:

- **Arrancar ya activado:** poner `start_enabled: true` en
  `config/settings.json`.
- **Sin bandeja disponible** (algunos entornos no la tienen): la app lo
  avisa por consola; usa `start_enabled: true` para verlo.

## Menú de interacción (clic en Palomo)

Una vez activado, **haz clic sobre la paloma** para abrir su menú de
acciones básicas:

- **Seguir el cursor** — persigue el ratón con suavidad, sin taparlo.
- **Deambular** — se mueve libremente entre zonas de la pantalla.
- **Posarse** — vuela a una zona estándar y se queda ahí.
- **Quedarse quieto** — se detiene en su sitio.
- **Desactivar Palomo** — lo oculta (se vuelve a activar desde la bandeja).
- **Salir** — cierra la aplicación.

> En modo *Seguir el cursor* la paloma mantiene la distancia contigo; si
> te cuesta hacerle clic, acércale el ratón con un movimiento rápido o
> cambia de modo desde el icono de la bandeja.

El modo con el que arranca depende de `allow_follow_cursor` /
`allow_roaming` en `config/settings.json`, pero puedes cambiarlo en
caliente desde este menú.

## Estados y modos

Palomo tiene varios estados (ver [04_pet_behavior.md](04_pet_behavior.md)):

### Roaming (deambular)

Palomo se mueve libremente por la pantalla de forma tranquila. Es
**opcional** y está controlado por:

```json
"palomo": { "allow_roaming": false }
```

### Follow cursor (seguir el cursor)

Palomo sigue el cursor real manteniendo una **distancia** para no
taparlo. **Nunca controla el cursor**, solo lo observa. Es **opcional**:

```json
"palomo": { "allow_follow_cursor": false },
"behavior": { "follow_cursor_distance": 60 }
```

### Perched (posada)

Tras un tiempo de inactividad, Palomo se **posa** en una de varias
**zonas estándar** de la pantalla (bordes, esquinas, laterales) para
simular una interacción natural. Palomo **no duerme**: se posa.

```json
"behavior": {
  "perch_enabled": true,
  "perch_after_seconds": 20,
  "random_perch_points": true
}
```

## Qué NO puede hacer Palomo

Estas reglas son obligatorias desde la v0.1:

- ❌ No hace **clics**.
- ❌ No controla el **mouse real**.
- ❌ No **bloquea** los clics del usuario (`click_through: true`).
- ❌ No **escribe texto** (en futuras versiones requerirá permiso
  explícito).
- ❌ No usa **IA, OCR ni captura de pantalla** en la v0.1.

Palomo se comporta como una pet / cursor visual, nunca como un
controlador del sistema.
