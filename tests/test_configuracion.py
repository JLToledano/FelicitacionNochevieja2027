"""Pruebas de la lectura y validación de la configuración."""

from datetime import UTC, datetime, time

import pytest

from felicitacion.configuracion import ConfiguracionError, cargar, validar


def test_configuracion_real_cumple_los_requisitos(ruta_configuracion):
    """La configuración contiene lo pedido en RF-06, RF-13 y RF-17."""
    configuracion = cargar(ruta_configuracion)

    assert [uno.texto for uno in configuracion.obstaculos] == [
        "Ensayo",
        "Entreno",
        "Café",
        "Trabajo",
        "Actuación",
        "Falta de apoyo a la Educación Pública",
    ]
    assert configuracion.textos.mensaje_final == (
        "Feliz año nuevo 2027. Por mantener todo en pie."
    )
    assert configuracion.lugar.nombre == "Parla"
    assert configuracion.momento.astimezone(UTC) == datetime(
        2026, 12, 31, 23, tzinfo=UTC
    )


@pytest.mark.parametrize(
    ("seccion", "clave", "valor", "campo"),
    [
        ("sitio", "titulo", "  ", "sitio.titulo"),
        ("sitio", "descripcion", 3, "sitio.descripcion"),
        ("sitio", "url", "http://ejemplo.es", "sitio.url"),
        ("sitio", "url", "https://", "sitio.url"),
        ("sitio", "url", "https://[", "sitio.url"),
        ("textos", "mensaje_final", "", "textos.mensaje_final"),
        ("lugar", "latitud", 91, "lugar.latitud"),
        ("lugar", "latitud", float("nan"), "lugar.latitud"),
        ("lugar", "longitud", "oeste", "lugar.longitud"),
        ("lugar", "longitud", True, "lugar.longitud"),
        ("momento", "fecha", datetime(2027, 1, 1), "momento.fecha"),
        ("momento", "fecha", time(0, 0), "momento.fecha"),
    ],
)
def test_valor_incorrecto_indica_el_campo(datos, seccion, clave, valor, campo):
    """Un valor incorrecto produce un error que nombra el campo."""
    datos[seccion][clave] = valor

    with pytest.raises(ConfiguracionError) as error:
        validar(datos)

    assert error.value.campo == campo
    assert campo in str(error.value)


@pytest.mark.parametrize("seccion", ["sitio", "textos", "lugar", "momento"])
def test_falta_una_seccion(datos, seccion):
    """El error indica qué sección falta."""
    del datos[seccion]

    with pytest.raises(ConfiguracionError) as error:
        validar(datos)

    assert error.value.campo == seccion


def test_numero_de_obstaculos_incorrecto(datos):
    """Deben definirse exactamente seis obstáculos."""
    datos["obstaculos"].pop()

    with pytest.raises(ConfiguracionError, match="exactamente 6"):
        validar(datos)


@pytest.mark.parametrize(
    ("clave", "valor"), [("dibujo", "dragon"), ("texto", ""), ("frase", None)]
)
def test_obstaculo_incorrecto_indica_su_posicion(datos, clave, valor):
    """El error permite encontrar el obstáculo que hay que corregir."""
    datos["obstaculos"][1][clave] = valor

    with pytest.raises(ConfiguracionError) as error:
        validar(datos)

    assert error.value.campo == f"obstaculos[2].{clave}"


def test_obstaculo_que_no_es_una_seccion(datos):
    """Un obstáculo escrito como texto se rechaza."""
    datos["obstaculos"][0] = "Ensayo"

    with pytest.raises(ConfiguracionError, match=r"obstaculos\[1\]"):
        validar(datos)


def test_url_termina_en_barra(datos):
    """La dirección se normaliza para poder añadirle rutas."""
    datos["sitio"]["url"] = "https://ejemplo.es/feliz"

    assert validar(datos).sitio.url == "https://ejemplo.es/feliz/"


@pytest.mark.parametrize("contenido", [b"[sitio", b"\xff\xfe"])
def test_archivo_ilegible(tmp_path, contenido):
    """Un archivo que no es TOML válido se explica con claridad."""
    ruta = tmp_path / "mal.toml"
    ruta.write_bytes(contenido)

    with pytest.raises(ConfiguracionError, match="no es un TOML válido"):
        cargar(ruta)


def test_archivo_inexistente(tmp_path):
    """El error indica la ruta que no se pudo leer."""
    with pytest.raises(ConfiguracionError, match="no se puede leer"):
        cargar(tmp_path / "nada.toml")
