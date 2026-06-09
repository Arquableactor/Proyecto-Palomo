# 01 · Instalación

## Requisitos

- **Python 3.11 o superior**
- **Ubuntu 24.04 LTS** (objetivo principal; otros Linux pueden funcionar)
- Entorno gráfico de escritorio (para mostrar el overlay)

La única dependencia de la v0.1 es **PySide6**.

## 1. Clonar el repositorio

```bash
git clone <URL-del-repositorio>
cd Proyecto-Palomo
```

## 2. Crear un entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate
```

> La carpeta `venv/` está ignorada por Git (ver `.gitignore`).

## 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

Esto instala PySide6.

## 4. Ejecutar el proyecto

```bash
python main.py
```

> **Importante:** Palomo arranca **DESACTIVADO** por defecto, así que al
> ejecutarlo no verás nada en pantalla. Eso es lo esperado en la v0.1.
> La activación manual se documenta en
> [02_how_to_use.md](02_how_to_use.md).

## 5. (Opcional) Ejecutar los tests

Los tests de lógica pura no necesitan entorno gráfico:

```bash
python -m unittest discover -s tests
```

## Solución de problemas

- **No aparece nada al ejecutar:** es el comportamiento por defecto
  (`start_enabled: false` en `config/settings.json`).
- **Error al importar PySide6:** asegúrate de haber activado el entorno
  virtual y de haber ejecutado `pip install -r requirements.txt`.
- **El overlay no es transparente o los clics no atraviesan:** depende
  del compositor (X11 / Wayland). Ver notas en
  [03_architecture.md](03_architecture.md) y el módulo
  `overlay/overlay_window.py`.
