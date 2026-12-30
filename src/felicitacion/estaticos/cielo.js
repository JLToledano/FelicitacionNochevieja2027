// El cielo real de Parla y el número que forman las estrellas.

const LADO_BLOQUE = 12;
const VIAJE = 0.6;

// Cifras de 5 por 7 puntos; cada almohadilla es una estrella.
const CIFRAS = [
  ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
  "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
  ".###.|#...#|....#|...#.|..#..|.#...|#####",
  "####.|....#|....#|.###.|....#|....#|####.",
  "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
  "#####|#....|####.|....#|....#|#...#|.###.",
  ".###.|#....|#....|####.|#...#|#...#|.###.",
  "#####|....#|...#.|..#..|..#..|.#...|.#...",
  ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
  ".###.|#...#|#...#|.####|....#|....#|.###.",
];

/** Las pantallas muy anchas ponen el número a un lado de Orión. */
export function esApaisada(ancho, alto) {
  return ancho >= alto * 1.5;
}

/**
 * Cielo fijo. Se pinta una vez y se descubre por bloques, como si el
 * paisaje pixelado se deshiciera de arriba abajo.
 */
export class Cielo {
  constructor(lienzo, estrellas, suave) {
    this.lienzo = lienzo;
    this.pincel = lienzo.getContext("2d");
    this.estrellas = estrellas;
    this.suave = suave;
    this.pintado = document.createElement("canvas");
    this.parte = 0;
  }

  /** Adapta el cielo a la pantalla; las medidas son píxeles CSS. */
  ajustar(ancho, alto, densidad) {
    this.ancho = ancho;
    this.alto = alto;
    for (const lienzo of [this.lienzo, this.pintado]) {
      lienzo.width = Math.round(ancho * densidad);
      lienzo.height = Math.round(alto * densidad);
    }
    this.pintarCielo(densidad);
    this.crearBloques(Math.round(LADO_BLOQUE * densidad));
    this.revelar(this.parte);
  }

  /** Lugar de una estrella en la pantalla: el alto es el encuadre. */
  situar({ x, y }) {
    const escala = this.alto / 2;
    return [this.ancho / 2 + x * escala, escala - y * escala];
  }

  pintarCielo(densidad) {
    const pincel = this.pintado.getContext("2d");
    pincel.setTransform(densidad, 0, 0, densidad, 0, 0);
    const degradado = pincel.createLinearGradient(0, 0, 0, this.alto);
    degradado.addColorStop(0, "#04060f");
    degradado.addColorStop(0.6, "#0a1130");
    degradado.addColorStop(1, "#1b2550");
    pincel.fillStyle = degradado;
    pincel.fillRect(0, 0, this.ancho, this.alto);
    for (const estrella of this.estrellas) {
      this.pintarEstrella(pincel, estrella);
    }
  }

  pintarEstrella(pincel, estrella) {
    const { magnitud } = estrella;
    const [x, y] = this.situar(estrella);
    const radio = Math.max(0.8, 2.8 - magnitud * 0.48);
    if (magnitud < 2.5) {
      const halo = pincel.createRadialGradient(x, y, 0, x, y, radio * 4);
      halo.addColorStop(0, "rgb(190 210 255 / 55%)");
      halo.addColorStop(1, "rgb(190 210 255 / 0%)");
      pincel.fillStyle = halo;
      pincel.fillRect(x - radio * 4, y - radio * 4, radio * 8, radio * 8);
    }
    pincel.globalAlpha = Math.min(1, 1.3 - magnitud * 0.1);
    pincel.fillStyle = "#ffffff";
    pincel.beginPath();
    pincel.arc(x, y, radio, 0, Math.PI * 2);
    pincel.fill();
    pincel.globalAlpha = 1;
  }

  crearBloques(lado) {
    this.lado = lado;
    this.bloques = [];
    const { width, height } = this.lienzo;
    for (let y = 0; y < height; y += lado) {
      for (let x = 0; x < width; x += lado) {
        const orden = 0.65 * (y / height) + 0.35 * Math.random();
        this.bloques.push({ x, y, orden });
      }
    }
    this.bloques.sort((a, b) => a.orden - b.orden);
    this.descubiertos = 0;
  }

  /** Descubre una parte del cielo, de 0 (nada) a 1 (todo). */
  revelar(parte) {
    if (parte < this.parte) {
      this.pincel.clearRect(0, 0, this.lienzo.width, this.lienzo.height);
      this.descubiertos = 0;
    }
    this.parte = parte;
    this.lienzo.style.opacity = this.suave ? parte : 1;
    if (parte >= 1 || (this.suave && parte > 0)) {
      this.pincel.drawImage(this.pintado, 0, 0);
      this.descubiertos = this.bloques.length;
      return;
    }
    const { lado } = this;
    while (
      this.descubiertos < this.bloques.length &&
      this.bloques[this.descubiertos].orden < parte
    ) {
      const { x, y } = this.bloques[this.descubiertos];
      const ancho = Math.min(lado, this.lienzo.width - x);
      const alto = Math.min(lado, this.lienzo.height - y);
      this.pincel.drawImage(
        this.pintado, x, y, ancho, alto, x, y, ancho, alto,
      );
      this.descubiertos += 1;
    }
  }

  /** Hace titilar con suavidad las estrellas más brillantes. */
  titilar(pincel, instante) {
    if (this.suave) {
      return;
    }
    pincel.fillStyle = "#ffffff";
    this.estrellas.forEach((estrella, indice) => {
      if (estrella.magnitud < 1.8) {
        const [x, y] = this.situar(estrella);
        const brillo = 0.5 + 0.5 * Math.sin(instante * 1.7 + indice * 2.4);
        const largo = 3 + 5 * brillo;
        pincel.globalAlpha = 0.25 + 0.35 * brillo;
        pincel.fillRect(x - largo, y - 0.5, largo * 2, 1);
        pincel.fillRect(x - 0.5, y - largo, 1, largo * 2);
      }
    });
    pincel.globalAlpha = 1;
  }
}

/** Número escrito con las estrellas del juego. */
export class Numero {
  constructor(texto, imagen, suave) {
    this.imagen = imagen;
    this.suave = suave;
    this.columnas = texto.length * 6 - 1;
    this.puntos = [...texto].flatMap((cifra, posicion) =>
      CIFRAS[Number(cifra)].split("|").flatMap((fila, y) =>
        [...fila].flatMap((punto, x) =>
          punto === "#"
            ? [
                {
                  columna: posicion * 6 + x,
                  fila: y,
                  origenX: Math.random(),
                  origenY: Math.random(),
                  retraso: Math.random() * (1 - VIAJE),
                },
              ]
            : [],
        ),
      ),
    );
  }

  /** Elige el sitio del número para no tapar Orión. */
  ajustar(ancho, alto, densidad) {
    this.ancho = ancho;
    this.alto = alto;
    const apaisada = esApaisada(ancho, alto);
    const hueco = apaisada ? ancho / 2 - alto * 0.3 - 32 : ancho * 0.82;
    const altura = apaisada ? alto * 0.3 : alto * 0.13;
    this.paso = Math.min(hueco / this.columnas, altura / 7);
    const izquierda = apaisada ? 24 + hueco / 2 : ancho / 2;
    this.x = izquierda - (this.paso * (this.columnas - 1)) / 2;
    this.y = apaisada
      ? alto / 2 - this.paso * 3
      : Math.max(24, alto * 0.06) + this.paso / 2;
    // Un múltiplo entero mantiene nítidos los píxeles.
    this.lado =
      (Math.max(1, Math.round((this.paso * densidad) / 9)) * 9) / densidad;
  }

  /** Dibuja las estrellas en camino; con `parte` 1 ya están quietas. */
  pintar(pincel, parte) {
    for (const punto of this.puntos) {
      const avance = Math.min(
        1,
        Math.max(0, (parte - punto.retraso) / VIAJE),
      );
      if (avance === 0) {
        continue;
      }
      const suavizado = 1 - (1 - avance) ** 3;
      const destinoX = this.x + punto.columna * this.paso;
      const destinoY = this.y + punto.fila * this.paso;
      const origenX = punto.origenX * this.ancho;
      const origenY = punto.origenY * this.alto;
      const parteViaje = this.suave ? 1 : suavizado;
      const x = origenX + (destinoX - origenX) * parteViaje;
      const y = origenY + (destinoY - origenY) * parteViaje;
      pincel.globalAlpha = Math.min(1, avance * 3);
      pincel.drawImage(
        this.imagen,
        x - this.lado / 2,
        y - this.lado / 2,
        this.lado,
        this.lado,
      );
    }
    pincel.globalAlpha = 1;
  }
}
