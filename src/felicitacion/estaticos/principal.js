// Punto de entrada de la página. El juego se añade en la tarea T5.

/** Lee los datos que el generador incluye en el HTML. */
export function leerDatos(documento = document) {
  return JSON.parse(documento.getElementById("datos").textContent);
}

const datos = leerDatos();
document.documentElement.dataset.obstaculos = datos.obstaculos.length;
