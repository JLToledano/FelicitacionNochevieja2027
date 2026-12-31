"""Pruebas de la creación de la página y de la línea de comandos."""

import json
import re

import pytest

from felicitacion import generador
from felicitacion.__main__ import main
from felicitacion.configuracion import cargar, validar


def _leer_datos(html):
    bloque = re.search(
        r'<script id="datos" type="application/json">(.*?)</script>',
        html,
        re.DOTALL,
    )
    return json.loads(bloque.group(1))


def test_genera_todos_los_archivos(ruta_configuracion, tmp_path):
    """El comando crea la página completa y termina bien (RF-21)."""
    destino = tmp_path / "sitio" / "dist"

    codigo = main(
        ["--config", str(ruta_configuracion), "--salida", str(destino)]
    )

    assert codigo == 0
    assert (destino / "index.html").is_file()
    assert (destino / "estaticos" / "principal.js").is_file()
    assert (destino / "estaticos" / "estilos.css").is_file()


def test_los_datos_llegan_intactos(ruta_configuracion):
    """La página recibe el mensaje exacto (RF-17) y los obstáculos."""
    datos = _leer_datos(generador.crear_html(cargar(ruta_configuracion)))

    assert datos["textos"]["mensaje_final"] == (
        "Feliz año nuevo 2027. Por mantener todo en pie."
    )
    assert len(datos["obstaculos"]) == 6
    assert datos["obstaculos"][-1]["dibujo"] == "muro"
    assert set(datos["cielo"][0]) == {"x", "y", "magnitud"}


def test_los_textos_se_escapan(datos):
    """Un texto con etiquetas no puede alterar el HTML."""
    texto = "</script><script>alert('x')</script>"
    datos["textos"]["inicio"] = texto

    html = generador.crear_html(validar(datos))

    assert "<script>alert" not in html
    assert _leer_datos(html)["textos"]["inicio"] == texto


def test_reemplaza_la_version_anterior(ruta_configuracion, tmp_path):
    """Al generar de nuevo desaparecen los archivos antiguos."""
    configuracion = cargar(ruta_configuracion)
    destino = tmp_path / "dist"
    generador.generar(configuracion, destino)
    (destino / "antiguo.txt").touch()

    generador.generar(configuracion, destino)

    assert not (destino / "antiguo.txt").exists()
    assert (destino / "index.html").is_file()
    assert list(tmp_path.iterdir()) == [destino]


def test_un_fallo_conserva_la_pagina_anterior(
    ruta_configuracion, tmp_path, monkeypatch
):
    """Si algo falla al generar, la última página sigue intacta."""
    configuracion = cargar(ruta_configuracion)
    destino = tmp_path / "dist"
    generador.generar(configuracion, destino)
    original = (destino / "index.html").read_bytes()

    def fallar(_):
        raise OSError("disco lleno")

    monkeypatch.setattr(generador, "crear_html", fallar)
    with pytest.raises(OSError, match="disco lleno"):
        generador.generar(configuracion, destino)

    assert (destino / "index.html").read_bytes() == original


def test_no_borra_carpetas_ajenas(ruta_configuracion, tmp_path, capsys):
    """El programa se niega a reemplazar archivos que no creó."""
    ajeno = tmp_path / "foto.txt"
    ajeno.write_text("importante", encoding="utf-8")

    codigo = main(
        ["--config", str(ruta_configuracion), "--salida", str(tmp_path)]
    )

    assert codigo == 1
    assert ajeno.read_text(encoding="utf-8") == "importante"
    assert "no creó este programa" in capsys.readouterr().err


def test_el_destino_no_puede_ser_un_archivo(ruta_configuracion, tmp_path):
    """Un archivo con el nombre del destino no se sobrescribe."""
    destino = tmp_path / "dist"
    destino.write_text("nota", encoding="utf-8")

    with pytest.raises(generador.DestinoError):
        generador.generar(cargar(ruta_configuracion), destino)

    assert destino.read_text(encoding="utf-8") == "nota"


def test_error_de_configuracion_en_la_consola(tmp_path, capsys):
    """El comando explica el error y no genera nada (RF-23)."""
    ruta = tmp_path / "mal.toml"
    ruta.write_text("[sitio]\n", encoding="utf-8")
    destino = tmp_path / "dist"

    codigo = main(["--config", str(ruta), "--salida", str(destino)])

    assert codigo == 1
    assert "Error en la configuración" in capsys.readouterr().err
    assert not destino.exists()


def test_la_pagina_cita_el_catalogo(ruta_configuracion, tmp_path):
    """La licencia de las estrellas exige citar su procedencia."""
    destino = tmp_path / "dist"
    generador.generar(cargar(ruta_configuracion), destino)
    html = (destino / "index.html").read_text(encoding="utf-8")
    creditos = (destino / "estaticos" / "creditos.txt").read_text(
        encoding="utf-8"
    )

    assert '<link rel="license" href="estaticos/creditos.txt">' in html
    assert "https://github.com/astronexus/HYG-Database" in creditos
    assert "https://creativecommons.org/licenses/by-sa/4.0/" in creditos
    # Junto al mensaje solo se cita el lugar y la hora.
    assert "HYG" not in html
    assert "El cielo de Parla a las 00:00 del 01/01/2027." in html


def test_la_pagina_pesa_menos_de_un_megabyte(ruta_configuracion, tmp_path):
    """Lo necesario para jugar cabe en 1 MB (RR-01)."""
    destino = tmp_path / "dist"
    generador.generar(cargar(ruta_configuracion), destino)

    peso = sum(
        archivo.stat().st_size
        for archivo in destino.rglob("*")
        if archivo.is_file() and archivo.name != generador.VISTA_PREVIA
    )
    assert peso < 1_000_000
