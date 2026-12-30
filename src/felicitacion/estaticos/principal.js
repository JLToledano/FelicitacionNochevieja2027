// Estados de la página, controles y bucle de animación.

import { Cielo, Numero } from "./cielo.js";
import { Escena, densidadPantalla, prepararDibujos } from "./dibujo.js";
import { Fuegos } from "./fuegos.js";
import { PASO, avanzar, crearPartida, saltar } from "./partida.js";

const TECLAS_SALTO = new Set(["Space", "ArrowUp"]);
// Una pausa larga, como cambiar de aplicación, no adelanta la partida.
const PAUSA_MAXIMA = 0.1;
// Segundos que dura cada parte del final.
const TRANSICION = 3.4;
const DESPEGUE = 0.5;
const FORMACION = 2.8;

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

const efectos = buscar("efectos");
const suave = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const cielo = new Cielo(buscar("cielo"), datos.cielo, suave);
const numero = new Numero(
  datos.anio,
  datos.dibujos.cifras,
  dibujos.estrella,
  suave,
);
const fuegos = new Fuegos(suave);

let estado = "inicio";
let tiempoEstado = 0;
let partida = crearPartida(medidas);
let anterior = 0;
let pendiente = 0;

function cambiarEstado(nuevo) {
  estado = nuevo;
  tiempoEstado = 0;
  document.body.dataset.estado = nuevo;
  for (const seccion of document.querySelectorAll("[data-seccion]")) {
    seccion.hidden = seccion.dataset.seccion !== nuevo;
  }
  buscar("saltar-juego").hidden = !["inicio", "juego"].includes(nuevo);
}

function jugar() {
  partida = crearPartida(medidas);
  pendiente = 0;
  escena.reiniciar();
  actualizarTextos();
  cambiarEstado("juego");
  lienzo.focus();
}

function mostrarCielo() {
  cielo.revelar(1);
  cambiarEstado("cielo");
}

function mostrarFinal() {
  fuegos.reiniciar();
  cambiarEstado("final");
  buscar("mensaje-final").focus();
}

function volverAlInicio() {
  partida = crearPartida(medidas);
  escena.reiniciar();
  cielo.revelar(0);
  limpiarEfectos();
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

function limpiarEfectos() {
  const pincel = efectos.getContext("2d");
  const densidad = densidadPantalla();
  pincel.setTransform(densidad, 0, 0, densidad, 0, 0);
  pincel.imageSmoothingEnabled = false;
  pincel.clearRect(0, 0, window.innerWidth, window.innerHeight);
  return pincel;
}

/** Pichu despega y el paisaje se convierte en el cielo. */
function pintarTransicion(transcurrido) {
  escena.pintar(partida, transcurrido, suave);
  const pincel = limpiarEfectos();
  if (!suave) {
    escena.pintarVuelo(pincel, partida.altura, tiempoEstado);
  }
  const parte = (tiempoEstado - DESPEGUE) / (TRANSICION - DESPEGUE);
  cielo.revelar(Math.min(1, Math.max(0, parte)));
  if (parte >= 1) {
    mostrarCielo();
  }
}

/** Las estrellas forman el año y después llegan los fuegos. */
function pintarNoche(transcurrido) {
  const pincel = limpiarEfectos();
  cielo.titilar(pincel, performance.now() / 1000);
  if (estado === "final") {
    fuegos.avanzar(transcurrido);
    fuegos.pintar(pincel, window.innerWidth, window.innerHeight);
    numero.pintar(pincel, 1);
  } else {
    numero.pintar(pincel, tiempoEstado / FORMACION);
    if (tiempoEstado >= FORMACION) {
      mostrarFinal();
    }
  }
}

function ajustar() {
  const medidasPantalla = [
    window.innerWidth,
    window.innerHeight,
    densidadPantalla(),
  ];
  escena.ajustar();
  cielo.ajustar(...medidasPantalla);
  numero.ajustar(...medidasPantalla);
  efectos.width = lienzo.width;
  efectos.height = lienzo.height;
}

function animar(ahora) {
  const transcurrido = Math.min((ahora - anterior) / 1000, PAUSA_MAXIMA);
  anterior = ahora;
  tiempoEstado += transcurrido;
  if (estado === "juego") {
    pendiente += transcurrido;
    while (pendiente >= PASO) {
      avanzar(partida);
      pendiente -= PASO;
    }
    actualizarTextos();
  }
  if (estado === "inicio") {
    escena.pintarCiudad(partida.distancia);
  } else if (estado === "juego") {
    escena.pintar(partida, transcurrido);
    if (partida.estado === "terminada") {
      cambiarEstado("transicion");
    }
  } else if (estado === "transicion") {
    pintarTransicion(transcurrido);
  } else {
    pintarNoche(transcurrido);
  }
  requestAnimationFrame(animar);
}

function pintarRetratos() {
  const imagen = dibujos.pichu_correr_2;
  for (const retrato of document.querySelectorAll(".retrato")) {
    retrato.width = imagen.width;
    retrato.height = imagen.height;
    retrato.getContext("2d").drawImage(imagen, 0, 0);
  }
}

buscar("jugar").addEventListener("click", jugar);
buscar("saltar-juego").addEventListener("click", mostrarCielo);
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
window.addEventListener("resize", ajustar);

ajustar();
pintarRetratos();
actualizarTextos();
cambiarEstado("inicio");
requestAnimationFrame((ahora) => {
  anterior = ahora;
  animar(ahora);
});
