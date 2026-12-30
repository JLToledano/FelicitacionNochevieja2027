"""Pruebas de la vista previa del enlace (RF-20)."""

from html.parser import HTMLParser

import pytest
from PIL import Image

from felicitacion import generador
from felicitacion.configuracion import cargar, validar

# Se informa de vistas previas que fallan por encima de 300 KB.
PESO_MAXIMO = 300_000
DORADO = (247, 201, 72)


class _Etiquetas(HTMLParser):
    """Reúne las etiquetas Open Graph de una página."""

    def __init__(self):
        super().__init__()
        self.valores = {}

    def handle_starttag(self, tag, attrs):
        atributos = dict(attrs)
        if atributos.get("property", "").startswith("og:"):
            self.valores[atributos["property"]] = atributos["content"]


def _etiquetas(configuracion):
    lector = _Etiquetas()
    lector.feed(generador.crear_html(configuracion))
    return lector.valores


@pytest.fixture
def ruta_imagen(ruta_configuracion, tmp_path):
    """Genera la página y devuelve la ruta de su imagen."""
    generador.generar(cargar(ruta_configuracion), tmp_path / "dist")
    return tmp_path / "dist" / "vista-previa.png"


def test_etiquetas_completas(ruta_configuracion):
    """WhatsApp recibe título, texto e imagen con dirección completa."""
    etiquetas = _etiquetas(cargar(ruta_configuracion))
    sitio = "https://jltoledano.github.io/FelicitacionNochevieja2027/"

    assert etiquetas["og:title"] == "Salto a 2027"
    assert etiquetas["og:description"] == (
        "Ayuda a Pichu a llegar al año nuevo"
    )
    assert etiquetas["og:url"] == sitio
    assert etiquetas["og:image"] == sitio + "vista-previa.png"


def test_las_etiquetas_escapan_los_textos(datos):
    """Unas comillas en el título no rompen la etiqueta."""
    datos["sitio"]["titulo"] = 'Salto "a" <2027>'

    assert _etiquetas(validar(datos))["og:title"] == 'Salto "a" <2027>'


def test_la_imagen_es_valida(ruta_imagen, ruta_configuracion):
    """La imagen mide lo que anuncian las etiquetas y pesa poco."""
    etiquetas = _etiquetas(cargar(ruta_configuracion))
    with Image.open(ruta_imagen) as imagen:
        assert imagen.format == "PNG"
        assert imagen.size == (1200, 630)
        assert etiquetas["og:image:type"] == "image/png"
        assert imagen.size == (
            int(etiquetas["og:image:width"]),
            int(etiquetas["og:image:height"]),
        )
    assert ruta_imagen.stat().st_size < PESO_MAXIMO


def test_el_anio_sobrevive_al_recorte(ruta_imagen):
    """El año completo cabe en el cuadrado central."""
    with Image.open(ruta_imagen) as imagen:
        puntos = imagen.convert("RGB")
    columnas = [
        x
        for x in range(0, 1200, 5)
        # Solo la zona del cielo donde está escrito el año.
        if any(puntos.getpixel((x, y)) == DORADO for y in range(0, 230, 5))
    ]

    assert 285 <= columnas[0] < columnas[-1] <= 915
    assert columnas[-1] - columnas[0] > 500


def test_la_imagen_es_reproducible(ruta_imagen, ruta_configuracion):
    """Dos generaciones seguidas crean la misma imagen."""
    primera = ruta_imagen.read_bytes()
    generador.generar(cargar(ruta_configuracion), ruta_imagen.parent)

    assert ruta_imagen.read_bytes() == primera


def test_no_hay_estrellas_en_el_suelo(ruta_imagen):
    """El suelo es de un solo color."""
    with Image.open(ruta_imagen) as imagen:
        suelo = imagen.convert("RGB").crop((0, 570, 1200, 630))

    assert len(suelo.getcolors()) == 1
