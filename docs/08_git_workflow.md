# 08 · Flujo de trabajo con Git

Trabajamos dos personas (Joshua y Deivy), así que mantener un flujo de
ramas claro es importante.

## Ramas principales

| Rama        | Para qué sirve                                          |
|-------------|---------------------------------------------------------|
| `main`      | Versión estable. **No se trabaja directo aquí.**        |
| `develop`   | Integración del trabajo en curso.                       |
| `feature/*` | Una rama por cada tarea/feature concreta.               |

## Regla de oro

> **Nunca se commitea directo en `main`.**

`main` solo recibe cambios mediante Pull Request desde `develop` cuando
hay una versión estable.

## Flujo para una tarea nueva

1. Sitúate en `develop` y actualízala:

   ```bash
   git checkout develop
   git pull origin develop
   ```

2. Crea una rama feature descriptiva:

   ```bash
   git checkout -b feature/nombre-descriptivo
   ```

   Ejemplo de este trabajo: `feature/project-structure`.

3. Trabaja y haz commits pequeños y claros:

   ```bash
   git add .
   git commit -m "Crear estructura inicial del proyecto"
   ```

4. Sube la rama:

   ```bash
   git push -u origin feature/nombre-descriptivo
   ```

5. Abre un **Pull Request** hacia `develop` en GitHub.

6. Tras revisión y aprobación, se hace **merge a `develop`**.

7. Cuando `develop` esté estable, se hace PR de `develop` → `main`.

## Convención de commits

- Mensajes en imperativo y claros:
  - `Agregar máquina de estados de la pet`
  - `Documentar instalación`
- Un commit = un cambio coherente. Evita commits gigantes que mezclan
  muchas cosas.

## Convención de nombres de ramas

- `feature/...` → nuevas funciones o estructura.
- `fix/...` → correcciones de errores.
- `docs/...` → cambios solo de documentación (opcional).

## Pull Requests

- Describe **qué** cambia y **por qué**.
- Enlaza el issue correspondiente (ej. `#3`).
- Pide revisión al otro integrante antes de hacer merge.
