"""Pruebas del cálculo del cielo."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from felicitacion.cielo import (
    calcular_cielo,
    cargar_catalogo,
    posicion_horizontal,
    proyectar,
)
from felicitacion.configuracion import cargar

REFERENCIA = json.loads(
    (Path(__file__).parent / "datos" / "usno_parla_2027.json").read_text(
        encoding="utf-8"
    )
)
MARGEN = 0.5
# Estrellas principales de Orión.
ORION = {
    "Betelgeuse",
    "Rigel",
    "Bellatrix",
    "Mintaka",
    "Alnilam",
    "Alnitak",
    "Saiph",
    "Meissa",
}
PROPORCION_MOVIL = 9 / 20


@pytest.fixture(scope="module")
def catalogo():
    """Devolver el catálogo incluido en el programa."""
    return cargar_catalogo()


@pytest.fixture
def lugar_y_momento(ruta_configuracion):
    """Devolver momento, latitud y longitud de la configuración."""
    configuracion = cargar(ruta_configuracion)
    lugar = configuracion.lugar
    return configuracion.momento, lugar.latitud, lugar.longitud


@pytest.mark.parametrize(
    "referencia",
    REFERENCIA["estrellas"],
    ids=[uno["nombre"] for uno in REFERENCIA["estrellas"]],
)
def test_coincide_con_el_observatorio_naval(
    catalogo, lugar_y_momento, referencia
):
    """La posición coincide con una fuente independiente (RF-13)."""
    estrella = next(
        una for una in catalogo if una.nombre == referencia["nombre"]
    )

    altura, acimut = posicion_horizontal(estrella, *lugar_y_momento)

    diferencia = (acimut - referencia["acimut"] + 180) % 360 - 180
    assert altura == pytest.approx(referencia["altura"], abs=MARGEN)
    assert diferencia == pytest.approx(0, abs=MARGEN)


def test_la_hora_local_equivale_a_la_utc(catalogo, lugar_y_momento):
    """Medianoche peninsular y las 23:00 UTC dan el mismo cielo."""
    momento, latitud, longitud = lugar_y_momento
    en_utc = datetime(2026, 12, 31, 23, tzinfo=UTC)

    assert calcular_cielo(
        catalogo, momento, latitud, longitud
    ) == calcular_cielo(catalogo, en_utc, latitud, longitud)


def test_orion_completo_cabe_en_un_movil(catalogo, lugar_y_momento):
    """Orión queda dentro del encuadre en una pantalla 9:20 (RF-15)."""
    de_orion = [
        una
        for una in catalogo
        if una.constelacion == "Ori" and una.magnitud <= 4.5
    ]
    assert {una.nombre for una in de_orion} >= ORION

    for estrella in de_orion:
        x, y = proyectar(*posicion_horizontal(estrella, *lugar_y_momento))
        assert abs(x) < PROPORCION_MOVIL, estrella
        assert abs(y) < 1, estrella


def test_incluye_todas_las_estrellas_del_encuadre(catalogo, lugar_y_momento):
    """No falta ninguna estrella de magnitud 4,5 o más (RF-14)."""
    esperadas = 0
    for estrella in catalogo:
        altura, acimut = posicion_horizontal(estrella, *lugar_y_momento)
        x, y = proyectar(altura, acimut)
        esperadas += (
            estrella.magnitud <= 4.5
            and altura > 0
            and abs(x) <= 2
            and abs(y) <= 1
        )

    puntos = calcular_cielo(catalogo, *lugar_y_momento)

    assert sum(punto.magnitud <= 4.5 for punto in puntos) == esperadas
    assert esperadas > 100


def test_el_catalogo_esta_completo(catalogo):
    """El catálogo cubre todo el cielo hasta la magnitud 4,5.

    A simple vista hay unas 900 estrellas de ese brillo.
    """
    assert 850 <= sum(una.magnitud <= 4.5 for una in catalogo) <= 1000
    assert all(0 <= una.ascension_recta < 360 for una in catalogo)
    assert all(-90 <= una.declinacion <= 90 for una in catalogo)
    assert "Sol" not in {una.nombre for una in catalogo}


def test_orientacion_del_encuadre():
    """El centro mira al sur, el este queda a la izquierda."""
    assert proyectar(45, 180) == pytest.approx((0, 0))
    assert proyectar(85, 180) == pytest.approx((0, 1))
    assert proyectar(5, 180) == pytest.approx((0, -1))
    assert proyectar(45, 150)[0] < 0 < proyectar(45, 210)[0]
