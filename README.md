# 🕊 Proyecto Palomo

Una **pet / cursor visual** para Linux: una mini paloma 2D flotante que
acompaña al usuario en el escritorio. Pensada como un "segundo cursor"
visual e inteligente, pero **sin controlar el sistema**.

## Estado actual

**Versión v0.1 — base estructural.**

Esta versión construye únicamente los cimientos: estructura del
proyecto, configuración, estados, ventana flotante, movimiento, follow
cursor y posado en varias zonas. **Sin IA, sin OCR, sin clics, sin
control del mouse.**

## Principios de seguridad

```txt
Palomo no controla el mouse.
Palomo no hace clics.
Palomo inicia desactivado por defecto.
```

Además, en la v0.1 Palomo **no bloquea los clics** del usuario
(`click_through`), **no escribe texto** y **no captura la pantalla**.

## Stack técnico

- **Python 3.11+**
- **PySide6** (interfaz / overlay)
- **JSON** para configuración
- **Markdown** para documentación
- **Git + GitHub**

## Instalación rápida

```bash
git clone <URL-del-repositorio>
cd Proyecto-Palomo
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

> Palomo arranca **desactivado**, así que al ejecutarlo no verás nada.
> Es el comportamiento esperado en la v0.1. Ver
> [docs/02_how_to_use.md](docs/02_how_to_use.md).

## ¿Qué hace la v0.1?

- Estructura modular y documentada.
- Pet 2D flotante, **desactivada por defecto**.
- Movimiento suave y dirección.
- **Roaming** y **follow cursor** opcionales (sin tapar el cursor).
- **Posado** en varias zonas estándar de la pantalla.
- Configuración centralizada en `config/settings.json`.

## ¿Qué NO hace la v0.1?

IA, Ollama, OpenAI, OCR, captura de pantalla, análisis de errores,
escritura automática, control del mouse, clics, voz, múltiples palomas
ni instaladores (`.deb`/AppImage/Flatpak). Todo eso queda para futuras
versiones.

## Integrantes

- **Joshua**
- **Deivy**

## Documentación

| Doc | Contenido |
|-----|-----------|
| [00 · Visión general](docs/00_project_overview.md) | Qué es y a dónde va el proyecto |
| [01 · Instalación](docs/01_installation.md) | Requisitos y puesta en marcha |
| [02 · Cómo usar](docs/02_how_to_use.md) | Activación, modos y límites |
| [03 · Arquitectura](docs/03_architecture.md) | Módulos y diseño |
| [04 · Comportamiento](docs/04_pet_behavior.md) | Estados y posado |
| [05 · Animación](docs/05_animation_guide.md) | Sprites y nombres |
| [06 · Personalización](docs/06_customization_guide.md) | Ajustes de `settings.json` |
| [07 · Mapa del código](docs/07_code_map.md) | Qué hace cada archivo |
| [08 · Flujo Git](docs/08_git_workflow.md) | Ramas y Pull Requests |

## Licencia

Por definir.