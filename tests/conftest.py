"""Datos compartidos por las pruebas."""

import tomllib
from pathlib import Path
from typing import Any

import pytest

RAIZ = Path(__file__).parent.parent
RUTA_CONFIGURACION = RAIZ / "config" / "felicitacion.toml"


@pytest.fixture
def ruta_configuracion() -> Path:
    """Devolver la ruta de la configuración real del proyecto."""
    return RUTA_CONFIGURACION


@pytest.fixture
def datos() -> dict[str, Any]:
    """Devolver una copia modificable de la configuración real."""
    return tomllib.loads(RUTA_CONFIGURACION.read_text(encoding="utf-8"))
