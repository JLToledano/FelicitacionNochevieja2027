// Estados de la página, controles y bucle de animación.

import { Escena, prepararDibujos } from "./dibujo.js";
import { PASO, avanzar, crearPartida, saltar } from "./partida.js";

const TECLAS_SALTO = new Set(["Space", "ArrowUp"]);
// Una pausa larga, como cambiar de aplicación, no adelanta la partida.
const PAUSA_MAXIMA = 0.1;

const buscar = (id) => document.getElementById(id);
const datos = JSON.parse(buscar("datos").textContent);
const dibujos = prepararDibujos(datos.dibujos);
const medidas = datos.obstaculos.map(({ dibujo }) => ({
  ancho: dibujos[dibujo].width,
  alto: dibujos[dibujo].height,
}));
const lienzo = buscar("lienzo");
const escena = new Escena(
  buscar("fondo"),
  lienzo,
  dibujos,
  datos.obstaculos,
);

let estado = "inicio";
let partida = crearPartida(medidas);
let anterior = 0;
let pendiente = 0;

function cambiarEstado(nuevo) {
  estado = nuevo;
  document.body.dataset.estado = nuevo;
  for (const seccion of document.querySelectorAll("[data-seccion]")) {
    seccion.hidden = seccion.dataset.seccion !== nuevo;
  }
  buscar("saltar-juego").hidden = nuevo === "final";
}

function jugar() {
  partida = crearPartida(medidas);
  pendiente = 0;
  escena.reiniciar();
  actualizarTextos();
  cambiarEstado("juego");
  lienzo.focus();
}

function mostrarFinal() {
  cambiarEstado("final");
  buscar("mensaje-final").focus();
}

function volverAlInicio() {
  partida = crearPartida(medidas);
  escena.reiniciar();
  cambiarEstado("inicio");
  buscar("jugar").focus();
}

function escribir(elemento, texto) {
  if (elemento.textContent !== texto) {
    elemento.textContent = texto;
  }
}

function actualizarTextos() {
  escribir(
    buscar("contador"),
    `${partida.recogidas} / ${partida.estrellas.length}`,
  );
  const tropieza = partida.estado === "tropiezo";
  escribir(
    buscar("frase"),
    tropieza ? datos.obstaculos[partida.actual].frase : "",
  );
}

function animar(ahora) {
  const transcurrido = Math.min((ahora - anterior) / 1000, PAUSA_MAXIMA);
  anterior = ahora;
  if (estado === "juego") {
    pendiente += transcurrido;
    while (pendiente >= PASO) {
      avanzar(partida);
      pendiente -= PASO;
    }
    actualizarTextos();
  }
  if (estado === "juego") {
    escena.pintar(partida, transcurrido);
  } else {
    escena.pintarCiudad(partida.distancia);
  }
  if (estado === "juego" && partida.estado === "terminada") {
    mostrarFinal();
  }
  requestAnimationFrame(animar);
}

function pintarRetrato() {
  const retrato = buscar("retrato");
  const imagen = dibujos.pichu_correr_2;
  retrato.width = imagen.width;
  retrato.height = imagen.height;
  retrato.getContext("2d").drawImage(imagen, 0, 0);
}

buscar("jugar").addEventListener("click", jugar);
buscar("saltar-juego").addEventListener("click", mostrarFinal);
buscar("repetir").addEventListener("click", volverAlInicio);
lienzo.addEventListener("pointerdown", () => {
  if (estado === "juego") {
    saltar(partida);
  }
});
document.addEventListener("keydown", (evento) => {
  const enBoton = evento.target instanceof HTMLButtonElement;
  if (estado === "juego" && TECLAS_SALTO.has(evento.code) && !enBoton) {
    evento.preventDefault();
    if (!evento.repeat) {
      saltar(partida);
    }
  }
});
window.addEventListener("resize", () => escena.ajustar());

pintarRetrato();
actualizarTextos();
cambiarEstado("inicio");
requestAnimationFrame((ahora) => {
  anterior = ahora;
  animar(ahora);
});
