"""Punto de entrada de Proyecto Palomo.

Este archivo solo arranca la aplicación. Toda la lógica vive en
``src/palomo``. Mantener este archivo lo más simple posible.
"""

from src.palomo.core.app import run_app


if __name__ == "__main__":
    run_app()
