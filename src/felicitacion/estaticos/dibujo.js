// Dibuja el juego en un lienzo. No decide nada sobre las reglas.

const ANCHO_VISTA = 150;
const ALTO_VISTA = 170;
const SUELO = 0.76;
const PICHU_X = 32;
const ANCHO_CIUDAD = 640;
const ALTO_CIUDAD = 110;
const TAMANO_LETRA = 14;

/** Píxeles reales por píxel CSS, con un límite para no malgastar. */
export function densidadPantalla() {
  return Math.min(window.devicePixelRatio || 1, 2);
}

/** Convierte los dibujos de texto en imágenes. */
export function prepararDibujos({ paleta, imagenes }) {
  return Object.fromEntries(
    Object.entries(imagenes).map(([nombre, filas]) => {
      const imagen = document.createElement("canvas");
      imagen.width = filas[0].length;
      imagen.height = filas.length;
      const pincel = imagen.getContext("2d");
      filas.forEach((fila, y) => {
        [...fila].forEach((color, x) => {
          if (color !== ".") {
            pincel.fillStyle = paleta[color];
            pincel.fillRect(x, y, 1, 1);
          }
        });
      });
      return [nombre, imagen];
    }),
  );
}

/**
 * Escena del juego: cielo, ciudad, obstáculos y Pichu.
 *
 * El cielo no cambia, así que tiene su propio lienzo y se pinta una vez.
 */
export class Escena {
  constructor(fondo, lienzo, dibujos, obstaculos) {
    this.fondo = fondo;
    this.lienzo = lienzo;
    this.pincel = lienzo.getContext("2d");
    this.dibujos = dibujos;
    this.carteles = obstaculos.map(({ texto }) => partirTexto(texto, 16));
    this.imagenes = obstaculos.map(({ dibujo }) => dibujos[dibujo]);
    this.lejos = crearCiudad(7, 45, 95, "#1d2a5c", "#32437f");
    this.cerca = crearCiudad(3, 18, 58, "#141d45", "#e9b949");
    this.luces = crearLuces(70);
    this.reiniciar();
    this.ajustar();
  }

  /** Olvida los restos de la partida anterior. */
  reiniciar() {
    this.trozos = [];
    this.rotos = new Set();
    this.instante = 0;
  }

  /** Adapta el lienzo al tamaño de la pantalla. */
  ajustar() {
    const densidad = densidadPantalla();
    const ancho = window.innerWidth;
    const alto = window.innerHeight;
    const ideal = Math.min(ancho / ANCHO_VISTA, alto / ALTO_VISTA);
    // Un número entero evita píxeles de distinto tamaño.
    this.escala = Math.max(1, Math.floor(ideal * densidad));
    this.lienzo.width = Math.round(ancho * densidad);
    this.lienzo.height = Math.round(alto * densidad);
    this.letra = (TAMANO_LETRA * densidad) / this.escala;
    this.ancho = this.lienzo.width / this.escala;
    this.alto = this.lienzo.height / this.escala;
    this.suelo = Math.round(this.alto * SUELO);
    this.pintarCielo();
  }

  pintarCielo() {
    this.fondo.width = this.lienzo.width;
    this.fondo.height = this.lienzo.height;
    const pincel = this.fondo.getContext("2d");
    pincel.scale(this.escala, this.escala);
    const degradado = pincel.createLinearGradient(0, 0, 0, this.suelo);
    degradado.addColorStop(0, "#0b1030");
    degradado.addColorStop(0.7, "#27306b");
    degradado.addColorStop(1, "#5b3f7d");
    pincel.fillStyle = degradado;
    pincel.fillRect(0, 0, this.ancho, this.alto);
    pincel.fillStyle = "#cdd6ff";
    for (const { x, y, lado } of this.luces) {
      pincel.fillRect(x * this.ancho, y * this.suelo, lado, lado);
    }
  }

  /** Dibuja un instante de la partida, con Pichu o sin él. */
  pintar(partida, transcurrido, conPichu = true) {
    this.instante += transcurrido;
    this.pintarCiudad(partida.distancia);
    const camara = partida.distancia - PICHU_X;
    this.pintarEstrellas(partida, camara);
    this.pintarObstaculos(partida, camara);
    if (conPichu) {
      this.pintarPichu(partida);
    }
    this.pintarTrozos(camara, transcurrido);
  }

  /** Borra el lienzo y dibuja la ciudad, sin personajes. */
  pintarCiudad(distancia) {
    const { pincel, suelo } = this;
    pincel.setTransform(this.escala, 0, 0, this.escala, 0, 0);
    pincel.imageSmoothingEnabled = false;
    pincel.clearRect(0, 0, this.ancho, this.alto);
    this.repetir(this.lejos, distancia * 0.12);
    this.repetir(this.cerca, distancia * 0.35);
    pincel.fillStyle = "#0d1230";
    pincel.fillRect(0, suelo, this.ancho, this.alto - suelo);
    pincel.fillStyle = "#4a5287";
    pincel.fillRect(0, suelo, this.ancho, 2);
    pincel.fillStyle = "#2a3163";
    for (let x = -(distancia % 24); x < this.ancho; x += 24) {
      pincel.fillRect(this.redondear(x), suelo + 9, 12, 2);
    }
  }

  repetir(imagen, avance) {
    for (let x = -(avance % ANCHO_CIUDAD); x < this.ancho; x += ANCHO_CIUDAD) {
      this.pincel.drawImage(
        imagen,
        this.redondear(x),
        this.suelo - ALTO_CIUDAD,
      );
    }
  }

  pintarEstrellas(partida, camara) {
    const imagen = this.dibujos.estrella;
    const vaiven = Math.sin(this.instante * 4);
    for (const { x, y, recogida } of partida.estrellas) {
      const izquierda = x - camara - imagen.width / 2;
      if (!recogida && this.seVe(izquierda, imagen.width)) {
        this.colocar(imagen, izquierda, y + imagen.height / 2 + vaiven);
      }
    }
  }

  pintarObstaculos(partida, camara) {
    partida.obstaculos.forEach((obstaculo, indice) => {
      if (obstaculo.chocado && obstaculo.superado) {
        this.romper(obstaculo, indice);
        return;
      }
      const izquierda = obstaculo.x - camara - obstaculo.ancho / 2;
      if (this.seVe(izquierda, obstaculo.ancho)) {
        this.colocar(this.imagenes[indice], izquierda, obstaculo.alto);
        this.pintarCartel(
          this.carteles[indice],
          obstaculo.x - camara,
          obstaculo.alto + 4,
        );
      }
    });
  }

  pintarCartel(lineas, centro, altura) {
    const { pincel, letra } = this;
    const interlineado = letra * 1.25;
    pincel.font = `bold ${letra}px ui-monospace, Menlo, Consolas, monospace`;
    pincel.textAlign = "center";
    pincel.textBaseline = "middle";
    const ancho =
      Math.max(...lineas.map((linea) => pincel.measureText(linea).width)) +
      letra;
    const alto = interlineado * lineas.length + letra * 0.4;
    const arriba = this.suelo - altura - alto;
    pincel.fillStyle = "#0b1030";
    pincel.fillRect(centro - ancho / 2, arriba, ancho, alto);
    pincel.fillStyle = "#fff6d6";
    lineas.forEach((linea, indice) => {
      pincel.fillText(
        linea,
        centro,
        arriba + letra * 0.2 + interlineado * (indice + 0.5),
      );
    });
  }

  pintarPichu(partida) {
    const { pincel, dibujos } = this;
    let imagen = dibujos.pichu_correr_2;
    if (partida.estado === "tropiezo") {
      imagen = dibujos.pichu_tropiezo;
    } else if (partida.altura > 0) {
      imagen = dibujos.pichu_salto;
    } else if (Math.floor(partida.distancia / 9) % 2 === 1) {
      imagen = dibujos.pichu_correr_1;
    }
    const sombra = Math.max(6, 16 - partida.altura / 8);
    pincel.fillStyle = "#070a1f";
    pincel.fillRect(PICHU_X - sombra / 2, this.suelo + 1, sombra, 2);
    this.colocar(
      imagen,
      PICHU_X - imagen.width / 2,
      partida.altura + imagen.height,
    );
  }

  /** Dibuja a Pichu despegando, en el lienzo que se le indique. */
  pintarVuelo(pincel, altura, tiempo) {
    const imagen = this.dibujos.pichu_salto;
    const { estrella } = this.dibujos;
    const subida = 30 * tiempo + 230 * tiempo ** 2;
    const x = PICHU_X + 34 * tiempo;
    const arriba = this.suelo - altura - subida - imagen.height;
    pincel.setTransform(this.escala, 0, 0, this.escala, 0, 0);
    pincel.imageSmoothingEnabled = false;
    for (let i = 1; i <= 7; i += 1) {
      const atras = i * 13;
      if (atras < subida) {
        pincel.globalAlpha = 1 - i / 8;
        pincel.drawImage(
          estrella,
          this.redondear(x - 5 - i * 2 + Math.sin(tiempo * 9 + i * 2) * 6),
          this.redondear(arriba + imagen.height + atras - 8),
        );
      }
    }
    pincel.globalAlpha = 1;
    pincel.drawImage(
      imagen,
      this.redondear(x - imagen.width / 2),
      this.redondear(arriba),
    );
  }

  /** Convierte un obstáculo en trozos que salen despedidos. */
  romper(obstaculo, indice) {
    if (this.rotos.has(indice)) {
      return;
    }
    this.rotos.add(indice);
    const imagen = this.imagenes[indice];
    const lado = 5;
    for (let y = 0; y < imagen.height; y += lado) {
      for (let x = 0; x < imagen.width; x += lado) {
        this.trozos.push({
          imagen,
          origenX: x,
          origenY: y,
          ancho: Math.min(lado, imagen.width - x),
          alto: Math.min(lado, imagen.height - y),
          x: obstaculo.x - obstaculo.ancho / 2 + x,
          y: obstaculo.alto - y,
          velocidadX: 30 + ((x * 7 + y * 13) % 90),
          velocidadY: 40 + ((x * 11 + y * 5) % 90),
        });
      }
    }
  }

  pintarTrozos(camara, transcurrido) {
    for (const trozo of this.trozos) {
      trozo.x += trozo.velocidadX * transcurrido;
      trozo.y += trozo.velocidadY * transcurrido;
      trozo.velocidadY -= 320 * transcurrido;
      this.pincel.drawImage(
        trozo.imagen,
        trozo.origenX,
        trozo.origenY,
        trozo.ancho,
        trozo.alto,
        this.redondear(trozo.x - camara),
        this.redondear(this.suelo - trozo.y),
        trozo.ancho,
        trozo.alto,
      );
    }
    this.trozos = this.trozos.filter(({ y }) => y > this.suelo - this.alto);
  }

  /** Coloca una imagen; `altura` es la de su borde superior. */
  colocar(imagen, x, altura) {
    this.pincel.drawImage(
      imagen,
      this.redondear(x),
      this.redondear(this.suelo - altura),
    );
  }

  /** Deja margen para los carteles, más anchos que los dibujos. */
  seVe(x, ancho) {
    return x < this.ancho + 60 && x + ancho > -60;
  }

  redondear(valor) {
    return Math.round(valor * this.escala) / this.escala;
  }
}

function partirTexto(texto, maximo) {
  const lineas = [""];
  for (const palabra of texto.split(/\s+/)) {
    const linea = `${lineas.at(-1)} ${palabra}`.trim();
    if (linea.length <= maximo) {
      lineas[lineas.length - 1] = linea;
    } else {
      lineas.push(palabra);
    }
  }
  return lineas.filter(Boolean);
}

/** Generador de números fijo: la ciudad es siempre la misma. */
function crearAzar(semilla) {
  let valor = semilla;
  return () => {
    valor = (valor * 16807) % 2147483647;
    return valor / 2147483647;
  };
}

function crearCiudad(semilla, minimo, maximo, color, ventana) {
  const azar = crearAzar(semilla * 7919);
  const imagen = document.createElement("canvas");
  imagen.width = ANCHO_CIUDAD;
  imagen.height = ALTO_CIUDAD;
  const pincel = imagen.getContext("2d");
  let x = 0;
  while (x < ANCHO_CIUDAD) {
    const ancho = Math.min(20 + Math.floor(azar() * 26), ANCHO_CIUDAD - x);
    const alto = Math.floor(minimo + azar() * (maximo - minimo));
    pincel.fillStyle = color;
    pincel.fillRect(x, ALTO_CIUDAD - alto, ancho - 2, alto);
    pincel.fillRect(x + 4, ALTO_CIUDAD - alto - 5, 1, 5);
    pincel.fillStyle = ventana;
    for (let y = ALTO_CIUDAD - alto + 5; y < ALTO_CIUDAD - 6; y += 8) {
      for (let v = x + 4; v < x + ancho - 6; v += 6) {
        if (azar() < 0.3) {
          pincel.fillRect(v, y, 2, 3);
        }
      }
    }
    x += ancho;
  }
  return imagen;
}

function crearLuces(cantidad) {
  const azar = crearAzar(2027);
  return Array.from({ length: cantidad }, () => ({
    x: azar(),
    y: azar() * 0.6,
    lado: azar() < 0.15 ? 1 : 0.5,
  }));
}
