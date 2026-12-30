"""Pruebas de la página generada en navegadores reales."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest
from playwright.sync_api import sync_playwright

from felicitacion.configuracion import cargar
from felicitacion.generador import generar

pytestmark = pytest.mark.navegador


class _Silencioso(SimpleHTTPRequestHandler):
    """Servidor de archivos que no escribe en la consola."""

    def log_message(self, *_):
        """Omitir el registro de cada petición."""


@pytest.fixture
def direccion(ruta_configuracion, tmp_path):
    """Servir la página generada en una dirección local."""
    destino = tmp_path / "dist"
    generar(cargar(ruta_configuracion), destino)
    manejador = partial(_Silencioso, directory=str(destino))
    with ThreadingHTTPServer(("127.0.0.1", 0), manejador) as servidor:
        Thread(target=servidor.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{servidor.server_port}/"
        servidor.shutdown()


@pytest.mark.parametrize("motor", ["chromium", "webkit"])
def test_la_pagina_abre_sin_errores(direccion, motor):
    """La página carga en un móvil sin errores ni recursos externos."""
    errores = []
    peticiones = []
    with sync_playwright() as playwright:
        navegador = getattr(playwright, motor).launch()
        pagina = navegador.new_page(viewport={"width": 360, "height": 640})
        pagina.on("pageerror", lambda error: errores.append(str(error)))
        pagina.on(
            "console",
            lambda mensaje: (
                errores.append(mensaje.text)
                if mensaje.type == "error"
                else None
            ),
        )
        pagina.on("request", lambda peticion: peticiones.append(peticion.url))
        pagina.goto(direccion)
        pagina.wait_for_selector("html[data-obstaculos='6']")
        titulo = pagina.locator("h1").inner_text()
        ancho = pagina.evaluate("document.documentElement.scrollWidth")
        navegador.close()

    assert titulo == "Ayuda a Pichu a llegar a 2027"
    assert errores == []
    assert ancho <= 360
    assert all(url.startswith((direccion, "data:")) for url in peticiones)
