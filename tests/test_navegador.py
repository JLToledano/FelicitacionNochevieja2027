"""Pruebas del juego en navegadores reales."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest
from conftest import RUTA_CONFIGURACION
from playwright.sync_api import expect, sync_playwright

from felicitacion.configuracion import cargar
from felicitacion.generador import generar

pytestmark = pytest.mark.navegador

MOVIL = {"width": 360, "height": 640}
# Instante, en milisegundos, del salto perfecto del primer obstáculo.
PRIMER_SALTO = 4050

# Sustituye el reloj de la animación: las imágenes solo avanzan cuando
# lo pide la prueba, y así no hay que esperar a que pase la partida.
RELOJ = """
let ahora = 0;
let siguiente = null;
window.requestAnimationFrame = (tarea) => { siguiente = tarea; return 1; };
window.adelantar = (milisegundos) => {
  for (const fin = ahora + milisegundos; ahora < fin; ahora += 1000 / 60) {
    const tarea = siguiente;
    siguiente = null;
    tarea?.(ahora);
  }
};
"""

# Importa las reglas y crea una partida con las medidas reales.
PREPARAR = """
const reglas = await import(new URL("estaticos/partida.js", location));
const datos = JSON.parse(document.getElementById("datos").textContent);
const medidas = datos.obstaculos.map(({ dibujo }) => {
  const filas = datos.dibujos.imagenes[dibujo];
  return { ancho: filas[0].length, alto: filas.length };
});
"""


class _Silencioso(SimpleHTTPRequestHandler):
    """Servidor de archivos que no escribe en la consola."""

    def log_message(self, *_):
        """Omitir el registro de cada petición."""


@pytest.fixture(scope="module")
def direccion(tmp_path_factory):
    """Servir la página generada en una dirección local."""
    destino = tmp_path_factory.mktemp("sitio") / "dist"
    generar(cargar(RUTA_CONFIGURACION), destino)
    manejador = partial(_Silencioso, directory=str(destino))
    with ThreadingHTTPServer(("127.0.0.1", 0), manejador) as servidor:
        Thread(target=servidor.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{servidor.server_port}/"
        servidor.shutdown()


@pytest.fixture(scope="module", params=["chromium", "webkit"])
def navegador(request):
    """Abrir cada motor una sola vez."""
    with sync_playwright() as playwright:
        abierto = getattr(playwright, request.param).launch()
        yield abierto
        abierto.close()


@pytest.fixture
def pagina(navegador, direccion):
    """Abrir la página en un móvil controlando la animación.

    Al terminar comprueba que no hubo errores ni recursos externos.
    """
    contexto = navegador.new_context(viewport=MOVIL, has_touch=True)
    pagina = contexto.new_page()
    errores = []
    peticiones = []
    pagina.on("pageerror", lambda error: errores.append(str(error)))
    pagina.on(
        "console",
        lambda mensaje: (
            errores.append(mensaje.text) if mensaje.type == "error" else None
        ),
    )
    pagina.on("request", lambda peticion: peticiones.append(peticion.url))
    pagina.add_init_script(RELOJ)
    pagina.goto(direccion)
    pagina.wait_for_selector("body[data-estado='inicio']")
    yield pagina
    contexto.close()
    assert errores == []
    assert all(url.startswith((direccion, "data:")) for url in peticiones)


def _adelantar(pagina, milisegundos):
    pagina.evaluate("(tiempo) => adelantar(tiempo)", milisegundos)


def _simular(pagina, codigo):
    return pagina.evaluate(f"(async () => {{ {PREPARAR} {codigo} }})()")


def test_pantalla_de_inicio(pagina):
    """El inicio muestra a Pichu, el objetivo y controles (RF-02)."""
    expect(pagina.locator("h1")).to_have_text("Ayuda a Pichu a llegar a 2027")
    expect(pagina.locator("#retrato")).to_be_visible()
    expect(pagina.get_by_text("Toca la pantalla para saltar")).to_be_visible()
    expect(pagina.get_by_role("button", name="Jugar")).to_be_visible()
    expect(pagina.get_by_role("button", name="Saltar juego")).to_be_visible()


@pytest.mark.parametrize(
    ("ancho", "alto"), [(360, 640), (430, 932), (740, 360), (1280, 720)]
)
def test_todo_cabe_en_la_pantalla(pagina, ancho, alto):
    """No hay desplazamiento horizontal y se puede jugar (RU-02)."""
    pagina.set_viewport_size({"width": ancho, "height": alto})

    assert pagina.evaluate("document.documentElement.scrollWidth") == ancho
    assert pagina.locator("#retrato").bounding_box()["height"] >= 87
    jugar = pagina.get_by_role("button", name="Jugar")
    expect(jugar).to_be_in_viewport(ratio=1)
    jugar.click()
    expect(pagina.locator("#contador")).to_have_text("0 / 27")


def test_sin_tocar_nada_se_llega_al_final(pagina):
    """La partida termina aunque nadie salte (RF-06, RF-08, RF-09)."""
    resultado = _simular(
        pagina,
        """
        const partida = reglas.crearPartida(medidas);
        const orden = [];
        let pausa = 0;
        let mayorPausa = 0;
        for (let i = 0; i < 6000 && partida.estado !== "terminada"; i++) {
          const antes = partida.estado;
          reglas.avanzar(partida);
          if (partida.estado === "tropiezo") {
            if (antes !== "tropiezo") orden.push(partida.actual);
            pausa += reglas.PASO;
            mayorPausa = Math.max(mayorPausa, pausa);
          } else {
            pausa = 0;
          }
        }
        return { estado: partida.estado, orden, mayorPausa };
        """,
    )

    assert resultado["estado"] == "terminada"
    assert resultado["orden"] == [0, 1, 2, 3, 4, 5]
    assert 0 < resultado["mayorPausa"] <= 1.5


def test_partida_perfecta(pagina):
    """Sin choques dura de 30 a 40 s y da 27 estrellas (RR-03)."""
    resultado = _simular(
        pagina,
        """
        const partida = reglas.crearPartida(medidas);
        while (partida.estado !== "terminada" && partida.tiempo < 60) {
          const muro = partida.obstaculos.at(-1);
          const siguiente = partida.obstaculos.find((o) => !o.superado);
          const antelacion = siguiente === muro ? 49 : 36;
          if (
            siguiente &&
            partida.altura === 0 &&
            siguiente.x - partida.distancia <= antelacion
          ) {
            reglas.saltar(partida);
          }
          reglas.avanzar(partida);
        }
        return {
          tiempo: partida.tiempo,
          choques: partida.obstaculos.filter((o) => o.chocado).length,
          recogidas: partida.recogidas,
          total: partida.estrellas.length,
        };
        """,
    )

    assert resultado["choques"] == 0
    assert 30 <= resultado["tiempo"] <= 40
    assert resultado["recogidas"] == resultado["total"] == 27


def test_hay_margen_para_saltar(pagina):
    """Cada obstáculo admite al menos 0,35 segundos de error."""
    margenes = _simular(
        pagina,
        """
        return medidas.map((_, objetivo) => {
          let aciertos = 0;
          for (let antelacion = 5; antelacion < 95; antelacion += 1.25) {
            const partida = reglas.crearPartida(medidas);
            partida.obstaculos.forEach((o, i) => {
              o.superado = i < objetivo;
            });
            const obstaculo = partida.obstaculos[objetivo];
            partida.distancia = obstaculo.x - antelacion;
            reglas.saltar(partida);
            while (!obstaculo.superado && !obstaculo.chocado) {
              reglas.avanzar(partida);
            }
            aciertos += obstaculo.chocado ? 0 : 1;
          }
          return aciertos * reglas.PASO;
        });
        """,
    )

    assert len(margenes) == 6
    assert min(margenes) >= 0.35


@pytest.mark.parametrize("control", ["toque", "ratón", "espacio"])
def test_controles_para_saltar(pagina, control):
    """Se salta con el dedo, el ratón o la barra espaciadora (RF-03)."""
    pagina.get_by_role("button", name="Jugar").click()
    _adelantar(pagina, PRIMER_SALTO)

    if control == "toque":
        pagina.touchscreen.tap(180, 400)
    elif control == "ratón":
        pagina.mouse.click(180, 400)
    else:
        pagina.keyboard.press("Space")
    _adelantar(pagina, 1500)

    expect(pagina.locator("#contador")).to_have_text("3 / 27")
    expect(pagina.locator("#frase")).to_be_empty()


def test_al_chocar_aparece_la_frase(pagina):
    """El tropiezo muestra su frase y después desaparece (RF-08)."""
    pagina.get_by_role("button", name="Jugar").click()

    _adelantar(pagina, 4800)
    expect(pagina.locator("#frase")).to_have_text("¡Texto, por favor!")

    _adelantar(pagina, 1200)
    expect(pagina.locator("#frase")).to_be_empty()


def test_recorrido_completo(pagina):
    """Tras la partida aparece el mensaje y se puede repetir."""
    pagina.get_by_role("button", name="Jugar").click()
    _adelantar(pagina, 42_000)

    expect(pagina.locator("#mensaje-final")).to_be_visible()
    expect(pagina.locator("#mensaje-final")).to_have_text(
        "Feliz año nuevo 2027. Por mantener todo en pie."
    )

    pagina.get_by_role("button", name="Volver a jugar").click()
    expect(pagina.get_by_role("button", name="Jugar")).to_be_visible()


@pytest.mark.parametrize("espera", [None, 0, 4800, 15_000])
def test_saltar_el_juego(pagina, espera):
    """Se puede saltar desde el inicio y durante la partida (RF-11)."""
    if espera is not None:
        pagina.get_by_role("button", name="Jugar").click()
        _adelantar(pagina, espera)

    pagina.get_by_role("button", name="Saltar juego").click()

    expect(pagina.locator("#mensaje-final")).to_be_visible()
    expect(pagina.locator("#contador")).to_be_hidden()
