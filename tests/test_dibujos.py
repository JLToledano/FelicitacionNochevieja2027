"""Pruebas de los dibujos pixelados."""

import json

import pytest

from felicitacion.configuracion import DIBUJOS, cargar
from felicitacion.generador import DIBUJOS as RUTA_DIBUJOS

DATOS = json.loads(RUTA_DIBUJOS.read_text(encoding="utf-8"))
IMAGENES = DATOS["imagenes"]


@pytest.mark.parametrize("nombre", IMAGENES)
def test_dibujo_bien_formado(nombre):
    """Todas las filas miden lo mismo y sus colores existen."""
    filas = IMAGENES[nombre]

    assert len({len(fila) for fila in filas}) == 1
    assert set("".join(filas)) <= set(DATOS["paleta"]) | {"."}


def test_existen_todos_los_dibujos():
    """Hay un dibujo para cada opción de la configuración."""
    fotogramas = {"correr_1", "correr_2", "salto", "tropiezo"}

    assert DIBUJOS <= set(IMAGENES)
    assert {f"pichu_{uno}" for uno in fotogramas} <= set(IMAGENES)
    assert "estrella" in IMAGENES


def test_el_muro_es_el_ultimo_y_el_mayor(ruta_configuracion):
    """El último obstáculo es el más grande (RF-07)."""
    obstaculos = cargar(ruta_configuracion).obstaculos
    areas = [
        len(IMAGENES[uno.dibujo]) * len(IMAGENES[uno.dibujo][0])
        for uno in obstaculos
    ]

    assert obstaculos[-1].dibujo == "muro"
    assert max(areas) == areas[-1]
    assert areas.count(areas[-1]) == 1


def test_cifras_bien_formadas():
    """Hay diez cifras de cinco por siete puntos."""
    assert len(DATOS["cifras"]) == 10
    for cifra in DATOS["cifras"]:
        assert [len(fila) for fila in cifra] == [5] * 7
        assert set("".join(cifra)) == {"#", "."}
