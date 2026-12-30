// Reglas del juego. Este módulo no dibuja ni conoce la pantalla.
//
// Las distancias se miden en píxeles del dibujo y los tiempos, en
// segundos. La posición de Pichu es la del centro de sus pies.

export const PASO = 1 / 60;

export const REGLAS = Object.freeze({
  velocidad: 75,
  gravedad: 443,
  impulso: 210.5,
  impulsoMuro: 290,
  // Distancia al muro a partir de la cual el salto es más alto.
  zonaMuro: 100,
  // Un toque un poco antes de aterrizar también cuenta.
  margenSalto: 0.15,
  duracionTropiezo: 1.2,
  primerObstaculo: 340,
  separacion: 390,
  separacionMuro: 440,
  // Los choques perdonan los bordes de los dibujos.
  semianchoPichu: 5,
  altoPichu: 29,
  margenLateral: 3,
  margenSuperior: 4,
});

/**
 * Crea una partida nueva.
 *
 * Recibe las medidas de los obstáculos, en orden: el último es el muro.
 */
export function crearPartida(medidas) {
  const muro = medidas.length - 1;
  const obstaculos = medidas.map(({ ancho, alto }, indice) => ({
    x:
      REGLAS.primerObstaculo +
      REGLAS.separacion * Math.min(indice, muro - 1) +
      (indice === muro ? REGLAS.separacionMuro : 0),
    ancho,
    alto,
    chocado: false,
    superado: false,
  }));
  return {
    estado: "corriendo",
    tiempo: 0,
    distancia: 0,
    altura: 0,
    velocidadVertical: 0,
    saltoPedido: 0,
    espera: 0,
    actual: -1,
    recogidas: 0,
    obstaculos,
    estrellas: colocarEstrellas(obstaculos),
  };
}

/** Pide un salto; se hará en cuanto Pichu toque el suelo. */
export function saltar(partida) {
  if (partida.estado === "corriendo") {
    partida.saltoPedido = REGLAS.margenSalto;
  }
}

/** Avanza la partida un PASO. */
export function avanzar(partida) {
  if (partida.estado === "terminada") {
    return;
  }
  partida.tiempo += PASO;
  moverEnVertical(partida);
  if (partida.estado === "tropiezo") {
    partida.espera -= PASO;
    if (partida.espera <= 0) {
      partida.obstaculos[partida.actual].superado = true;
      partida.estado = "corriendo";
    }
    return;
  }
  partida.distancia += REGLAS.velocidad * PASO;
  recogerEstrellas(partida);
  comprobarObstaculos(partida);
}

/** Tres estrellas sobre cada obstáculo bajo y tres entre ellos. */
function colocarEstrellas(obstaculos) {
  const estrellas = [];
  const bajos = obstaculos.slice(0, -1);
  bajos.forEach(({ x }, indice) => {
    estrellas.push(
      { x: x - 16, y: 44 },
      { x, y: 54 },
      { x: x + 16, y: 44 },
    );
    if (indice > 0) {
      const centro = (x + obstaculos[indice + 1].x) / 2;
      estrellas.push(
        { x: centro - 16, y: 16 },
        { x: centro, y: 16 },
        { x: centro + 16, y: 16 },
      );
    }
  });
  return estrellas.map((estrella) => ({ ...estrella, recogida: false }));
}

function moverEnVertical(partida) {
  const enSuelo = partida.altura === 0;
  if (enSuelo && partida.saltoPedido > 0) {
    partida.velocidadVertical = impulsoActual(partida);
    partida.saltoPedido = 0;
  } else if (enSuelo) {
    return;
  }
  partida.saltoPedido = Math.max(0, partida.saltoPedido - PASO);
  // Integración exacta: el salto alcanza siempre la misma altura.
  partida.altura +=
    partida.velocidadVertical * PASO - (REGLAS.gravedad * PASO ** 2) / 2;
  partida.velocidadVertical -= REGLAS.gravedad * PASO;
  if (partida.altura <= 0) {
    partida.altura = 0;
    partida.velocidadVertical = 0;
  }
}

function impulsoActual(partida) {
  const muro = partida.obstaculos.at(-1);
  const cerca = muro.x - partida.distancia <= REGLAS.zonaMuro;
  return cerca ? REGLAS.impulsoMuro : REGLAS.impulso;
}

function recogerEstrellas(partida) {
  for (const estrella of partida.estrellas) {
    if (
      !estrella.recogida &&
      Math.abs(estrella.x - partida.distancia) < 10 &&
      estrella.y > partida.altura - 3 &&
      estrella.y < partida.altura + REGLAS.altoPichu + 3
    ) {
      estrella.recogida = true;
      partida.recogidas += 1;
    }
  }
}

function comprobarObstaculos(partida) {
  partida.obstaculos.forEach((obstaculo, indice) => {
    if (obstaculo.superado) {
      return;
    }
    const separacion = partida.distancia - obstaculo.x;
    const alcance =
      obstaculo.ancho / 2 - REGLAS.margenLateral + REGLAS.semianchoPichu;
    if (separacion > alcance) {
      obstaculo.superado = true;
    } else if (
      separacion > -alcance &&
      partida.altura < obstaculo.alto - REGLAS.margenSuperior
    ) {
      obstaculo.chocado = true;
      partida.actual = indice;
      partida.estado = "tropiezo";
      partida.espera = REGLAS.duracionTropiezo;
      partida.saltoPedido = 0;
      partida.velocidadVertical = Math.min(0, partida.velocidadVertical);
    }
  });
  const muro = partida.obstaculos.at(-1);
  if (muro.superado && partida.distancia > muro.x + muro.ancho / 2) {
    partida.estado = "terminada";
  }
}
