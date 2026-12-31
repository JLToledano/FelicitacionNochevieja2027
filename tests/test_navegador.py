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
MENSAJE = "Feliz año nuevo 2027. Por mantener todo en pie."
# Instante, en milisegundos, del salto perfecto del primer obstáculo.
PRIMER_SALTO = 4050

# Sustituye el reloj de la animación: las imágenes solo avanzan cuando
# lo pide la prueba, y así no hay que esperar a que pase la partida.
RELOJ = """
let ahora = 0;
let siguiente = null;
window.requestAnimationFrame = (tarea) => { siguiente = tarea; return 1; };
window.leerReloj = () => ahora;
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


def _estado(pagina):
    return pagina.evaluate("document.body.dataset.estado")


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
    _adelantar(pagina, 50_000)

    expect(pagina.locator("#mensaje-final")).to_be_visible()
    expect(pagina.locator("#mensaje-final")).to_have_text(MENSAJE)
    expect(pagina.locator("#mensaje-final")).to_be_focused()

    pagina.get_by_role("button", name="Volver a jugar").click()
    expect(pagina.get_by_role("button", name="Jugar")).to_be_visible()


@pytest.mark.parametrize("espera", [None, 0, 4800, 15_000])
def test_saltar_el_juego(pagina, espera):
    """Se puede saltar desde el inicio y durante la partida (RF-11)."""
    if espera is not None:
        pagina.get_by_role("button", name="Jugar").click()
        _adelantar(pagina, espera)

    pagina.get_by_role("button", name="Saltar juego").click()

    assert _estado(pagina) == "cielo"
    _adelantar(pagina, 3000)
    expect(pagina.locator("#mensaje-final")).to_be_visible()
    expect(pagina.locator("#contador")).to_be_hidden()


def test_transicion_en_menos_de_cuatro_segundos(pagina):
    """Tras el muro, el paisaje se convierte en el cielo (RF-12)."""
    pagina.get_by_role("button", name="Jugar").click()

    resultado = pagina.evaluate(
        """() => {
          const opacos = () => {
            const lienzo = document.getElementById("cielo");
            const { width, height } = lienzo;
            const { data } = lienzo
              .getContext("2d")
              .getImageData(0, 0, width, height);
            let suma = 0;
            for (let i = 3; i < data.length; i += 4) suma += data[i] === 255;
            return suma / (width * height);
          };
          const hasta = (estado) => {
            let tiempo = 0;
            while (document.body.dataset.estado !== estado && tiempo < 60) {
              adelantar(16);
              tiempo += 1 / 60;
            }
            return tiempo;
          };
          hasta("transicion");
          const antes = opacos();
          adelantar(2000);
          const durante = opacos();
          const duracion = 2 + hasta("cielo");
          return { antes, durante, despues: opacos(), duracion };
        }"""
    )

    assert resultado["antes"] == 0
    assert 0.1 < resultado["durante"] < 0.9
    assert resultado["despues"] == 1
    assert resultado["duracion"] <= 4


def test_el_cielo_dibuja_cada_estrella(pagina):
    """Hay un punto brillante donde va cada estrella (RF-14)."""
    pagina.get_by_role("button", name="Saltar juego").click()

    apagadas = pagina.evaluate(
        """() => {
          const { cielo } = JSON.parse(
            document.getElementById("datos").textContent,
          );
          const lienzo = document.getElementById("cielo");
          const pincel = lienzo.getContext("2d");
          const { width, height } = lienzo;
          return cielo.filter(({ x, y, magnitud }) => {
            const px = Math.round(width / 2 + (x * height) / 2) - 1;
            const py = Math.round(height / 2 - (y * height) / 2) - 1;
            if (magnitud > 4.5 || px < 1 || py < 1) return false;
            if (px > width - 4 || py > height - 4) return false;
            const { data } = pincel.getImageData(px, py, 3, 3);
            return Math.max(...data.filter((_, i) => i % 4 === 0)) < 80;
          }).length;
        }"""
    )

    assert apagadas == 0


@pytest.mark.parametrize(
    ("ancho", "alto"), [(360, 640), (430, 932), (740, 360), (1280, 720)]
)
def test_las_estrellas_forman_el_anio(pagina, ancho, alto):
    """Aparece «2027» sin haber recogido nada y sin taparse (RF-16)."""
    pagina.set_viewport_size({"width": ancho, "height": alto})
    pagina.get_by_role("button", name="Saltar juego").click()
    # Justo antes de los fuegos solo están las estrellas del número.
    _adelantar(pagina, 2780)

    dorado = pagina.evaluate(
        """() => {
          const lienzo = document.getElementById("efectos");
          const { width, height } = lienzo;
          const { data } = lienzo
            .getContext("2d")
            .getImageData(0, 0, width, height);
          const caja = [width, height, 0, 0];
          for (let i = 0; i < data.length; i += 4) {
            const dorado =
              data[i] > 230 && data[i + 1] > 180 && data[i + 2] < 100;
            if (!dorado || data[i + 3] < 250) continue;
            const x = (i / 4) % width;
            const y = Math.floor(i / 4 / width);
            caja[0] = Math.min(caja[0], x);
            caja[1] = Math.min(caja[1], y);
            caja[2] = Math.max(caja[2], x);
            caja[3] = Math.max(caja[3], y);
          }
          return caja;
        }"""
    )
    izquierda, arriba, derecha, abajo = dorado
    assert 0 <= izquierda < derecha <= ancho
    assert 0 <= arriba < abajo <= alto
    # 23 columnas por 7 filas: es más ancho que alto.
    assert 2.5 < (derecha - izquierda) / (abajo - arriba) < 4.5

    _adelantar(pagina, 200)
    tarjeta = pagina.locator(".tarjeta")
    expect(tarjeta).to_be_in_viewport(ratio=1)
    expect(tarjeta.locator(".retrato")).to_be_in_viewport(ratio=1)
    caja = tarjeta.bounding_box()
    assert abajo < caja["y"] or derecha < caja["x"]


@pytest.mark.parametrize("suave", ["false", "true"])
def test_los_fuegos_no_deslumbran(pagina, suave):
    """Nunca hay más de tres estallidos en un segundo (RU-04)."""
    estallidos = pagina.evaluate(
        f"""async () => {{
          const {{ Fuegos }} = await import(
            new URL("estaticos/fuegos.js", location)
          );
          const fuegos = new Fuegos({suave});
          const momentos = [];
          for (let t = 0; t < 40; t += 1 / 60) {{
            const cuantos = fuegos.avanzar(1 / 60);
            for (let i = 0; i < cuantos; i++) momentos.push(t);
          }}
          return momentos;
        }}"""
    )

    assert len(estallidos) >= 10
    for momento in estallidos:
        en_un_segundo = [
            uno for uno in estallidos if momento <= uno < momento + 1
        ]
        assert len(en_un_segundo) <= 3


def test_movimiento_reducido(navegador, direccion):
    """Con movimiento reducido también se llega al mensaje (RU-05)."""
    contexto = navegador.new_context(viewport=MOVIL, reduced_motion="reduce")
    pagina = contexto.new_page()
    pagina.add_init_script(RELOJ)
    pagina.goto(direccion)
    pagina.get_by_role("button", name="Jugar").click()
    _adelantar(pagina, 50_000)

    expect(pagina.locator("#mensaje-final")).to_have_text(MENSAJE)
    contexto.close()


def test_se_puede_repetir_todo(pagina):
    """Al volver al inicio desaparece el cielo y se juega de nuevo."""
    pagina.get_by_role("button", name="Saltar juego").click()
    _adelantar(pagina, 5000)
    pagina.get_by_role("button", name="Volver a jugar").click()
    pagina.get_by_role("button", name="Jugar").click()
    _adelantar(pagina, 1000)

    vacio = pagina.evaluate(
        """["cielo", "efectos"].every((id) => {
          const lienzo = document.getElementById(id);
          const { width, height } = lienzo;
          return lienzo
            .getContext("2d")
            .getImageData(0, 0, width, height)
            .data.every((valor) => valor === 0);
        })"""
    )
    assert vacio
    assert _estado(pagina) == "juego"


def test_no_guarda_datos(pagina):
    """Tras un recorrido completo no queda nada guardado (RA-01)."""
    pagina.get_by_role("button", name="Jugar").click()
    _adelantar(pagina, 50_000)

    expect(pagina.locator("#mensaje-final")).to_be_visible()
    assert pagina.context.cookies() == []
    assert pagina.evaluate("localStorage.length + sessionStorage.length") == 0


def test_contraste_de_los_textos(pagina):
    """Los textos se leen incluso sobre un destello blanco (RU-03)."""
    contrastes = pagina.evaluate(
        """() => {
          const leer = (color) => color.match(/[\\d.]+/g).map(Number);
          const luz = (color) => {
            const [r, g, b] = color.map((canal) => {
              const parte = canal / 255;
              return parte <= 0.04045
                ? parte / 12.92
                : ((parte + 0.055) / 1.055) ** 2.4;
            });
            return 0.2126 * r + 0.7152 * g + 0.0722 * b;
          };
          const fondo = (elemento) => {
            if (!elemento) return [255, 255, 255];
            const color = getComputedStyle(elemento).backgroundColor;
            const [r, g, b, alfa = 1] = leer(color);
            if (alfa === 1) return [r, g, b];
            const detras = fondo(elemento.parentElement);
            return [r, g, b].map(
              (canal, i) => canal * alfa + detras[i] * (1 - alfa),
            );
          };
          const textos = "h1, p, button";
          document.body.style.background = "#ffffff";
          return [...document.querySelectorAll(textos)].map((uno) => {
            const claro = luz(leer(getComputedStyle(uno).color).slice(0, 3));
            const oscuro = luz(fondo(uno));
            const [menor, mayor] = [claro, oscuro].sort((a, b) => a - b);
            return [uno.id || uno.className, (mayor + 0.05) / (menor + 0.05)];
          });
        }"""
    )

    assert len(contrastes) >= 9
    assert [uno for uno in contrastes if uno[1] < 4.5] == []


# Sintetizador de mentira que anota cada nota en vez de tocarla.
SINTETIZADOR = """
window.notas = [];
window.volumenes = [];
const parametro = (alCambiar) => ({
  value: 0,
  setValueAtTime(valor) { alCambiar?.(valor); },
  linearRampToValueAtTime() {},
  exponentialRampToValueAtTime() {},
  setTargetAtTime(valor) { window.volumenes.push(valor); },
});
window.AudioContext = window.webkitAudioContext = class {
  state = "suspended";
  destination = {};
  get currentTime() { return leerReloj() / 1000; }
  async resume() { this.state = "running"; }
  async suspend() { this.state = "suspended"; }
  createGain() { return { gain: parametro(), connect: (otro) => otro }; }
  createOscillator() {
    const nota = {};
    return {
      set type(valor) { nota.onda = valor; },
      frequency: parametro((tono) => { nota.tono = tono; }),
      connect: (otro) => otro,
      start: (inicio) => window.notas.push({ ...nota, inicio }),
      stop() {},
    };
  }
};
"""


@pytest.fixture
def pagina_sonora(pagina):
    """Abrir la página con el sintetizador que anota las notas."""
    pagina.add_init_script(SINTETIZADOR)
    pagina.reload()
    pagina.wait_for_selector("body[data-estado='inicio']")
    return pagina


def _contar(pagina, condicion):
    return pagina.evaluate(f"notas.filter((nota) => {condicion}).length")


def test_la_musica_empieza_al_pulsar_un_boton(pagina_sonora):
    """Nada suena al abrir; tras «Jugar» hay música (RF-24)."""
    _adelantar(pagina_sonora, 2000)
    assert _contar(pagina_sonora, "true") == 0

    pagina_sonora.get_by_role("button", name="Jugar").click()
    _adelantar(pagina_sonora, 2000)

    assert _contar(pagina_sonora, "nota.onda === 'triangle'") > 5


def test_efectos_de_sonido(pagina_sonora):
    """Suenan el salto, la estrella y el choque (RF-25)."""
    salto = "nota.onda === 'square'"
    choque = "nota.onda === 'sawtooth'"
    estrella = "nota.tono === 988"
    pagina_sonora.get_by_role("button", name="Jugar").click()
    _adelantar(pagina_sonora, PRIMER_SALTO)
    assert _contar(pagina_sonora, f"{salto} || {choque} || {estrella}") == 0

    pagina_sonora.keyboard.press("Space")
    _adelantar(pagina_sonora, 1000)
    assert _contar(pagina_sonora, salto) == 1
    assert _contar(pagina_sonora, estrella) == 3
    assert _contar(pagina_sonora, choque) == 0

    # Sin más saltos, choca con los cinco obstáculos restantes.
    _adelantar(pagina_sonora, 45_000)
    assert _contar(pagina_sonora, choque) == 5


def test_silenciar(pagina_sonora):
    """Los dos botones silencian y siempre coinciden (RF-26)."""
    pagina_sonora.get_by_role("button", name="Jugar").click()
    boton = pagina_sonora.get_by_role("button", name="Sonido")
    boton.click()
    expect(boton).to_have_attribute("aria-pressed", "false")
    assert pagina_sonora.evaluate("volumenes.at(-1)") == 0

    # El teclado sigue sirviendo para saltar, no para el botón.
    expect(pagina_sonora.locator("#lienzo")).to_be_focused()

    pagina_sonora.get_by_role("button", name="Saltar juego").click()
    _adelantar(pagina_sonora, 3000)
    expect(boton).to_have_count(1)
    expect(boton).to_have_attribute("aria-pressed", "false")
    boton.click()
    expect(boton).to_have_attribute("aria-pressed", "true")
    assert pagina_sonora.evaluate("volumenes.at(-1)") > 0


def test_sin_sintetizador_tambien_se_juega(pagina):
    """Un navegador sin sonido llega igualmente al mensaje."""
    pagina.add_init_script(
        "window.AudioContext = window.webkitAudioContext = undefined;"
    )
    pagina.reload()
    pagina.wait_for_selector("body[data-estado='inicio']")
    pagina.get_by_role("button", name="Sonido").click()
    pagina.get_by_role("button", name="Jugar").click()
    _adelantar(pagina, 50_000)

    expect(pagina.locator("#mensaje-final")).to_be_visible()


def test_los_controles_no_se_tapan(pagina):
    """El marcador más largo cabe junto a los botones a 360 píxeles."""
    pagina.get_by_role("button", name="Jugar").click()
    pagina.evaluate(
        "document.getElementById('contador').textContent = '27 / 27'"
    )

    marcador = pagina.locator(".marcador").bounding_box()
    controles = pagina.locator("#controles").bounding_box()
    assert marcador["x"] + marcador["width"] + 4 <= controles["x"]
    assert controles["x"] + controles["width"] <= MOVIL["width"]
