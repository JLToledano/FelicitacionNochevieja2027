// Fuegos artificiales. Nunca estallan más de dos por segundo, muy por
// debajo del límite de tres destellos recomendado para la fotosensibilidad.

const COLORES = ["#f7c948", "#ff8a7a", "#7fd6ff", "#8ee6a8", "#d6a8ff"];
const SUBIDA = 0.9;
const INICIO_ANIMADO = 12;
const CHISPAS = 56;

export class Fuegos {
  constructor(suave, azar = Math.random) {
    this.suave = suave;
    this.azar = azar;
    this.reiniciar();
  }

  reiniciar() {
    this.cohetes = [];
    this.estallidos = [];
    this.tiempo = 0;
    this.espera = 0;
  }

  /** Tiempo entre lanzamientos: animado al principio y después calmado. */
  intervalo() {
    if (this.suave) {
      return 2.5;
    }
    return this.tiempo < INICIO_ANIMADO ? 0.6 : 1.8;
  }

  /** Avanza la animación. Devuelve cuántos cohetes han estallado. */
  avanzar(transcurrido) {
    this.tiempo += transcurrido;
    this.espera -= transcurrido;
    if (this.espera <= 0) {
      this.espera = this.intervalo();
      this.lanzar();
    }
    const listos = this.cohetes.filter((uno) => uno.edad >= SUBIDA);
    this.cohetes = this.cohetes.filter((uno) => uno.edad < SUBIDA);
    this.estallidos.push(...listos.map((uno) => ({ ...uno, edad: 0 })));
    for (const uno of [...this.cohetes, ...this.estallidos]) {
      uno.edad += transcurrido;
    }
    this.estallidos = this.estallidos.filter((uno) => uno.edad < uno.vida);
    return listos.length;
  }

  lanzar() {
    this.cohetes.push({
      edad: 0,
      vida: this.suave ? 3 : 2.1,
      // Posición y tamaño relativos a la pantalla.
      x: 0.12 + this.azar() * 0.76,
      y: 0.1 + this.azar() * 0.42,
      radio: 0.75 + this.azar() * 0.5,
      giro: this.azar(),
      color: COLORES[Math.floor(this.azar() * COLORES.length)],
    });
  }

  pintar(pincel, ancho, alto) {
    const base = Math.min(ancho, alto) * 0.27;
    if (!this.suave) {
      for (const cohete of this.cohetes) {
        const avance = 1 - (1 - cohete.edad / SUBIDA) ** 2;
        const y = alto + (cohete.y * alto - alto) * avance;
        pincel.globalAlpha = 0.8;
        pincel.fillStyle = cohete.color;
        pincel.fillRect(cohete.x * ancho - 1.5, y, 3, 18);
      }
    }
    for (const estallido of this.estallidos) {
      this.pintarEstallido(pincel, estallido, ancho, alto, base);
    }
    pincel.globalAlpha = 1;
  }

  pintarEstallido(pincel, estallido, ancho, alto, base) {
    const parte = estallido.edad / estallido.vida;
    const apertura = this.suave ? 0.85 : 1 - (1 - parte) ** 3;
    const caida = this.suave ? 0 : parte ** 2 * base * 0.5;
    pincel.globalAlpha = this.suave
      ? Math.sin(parte * Math.PI) * 0.7
      : 1 - parte ** 2.5;
    pincel.strokeStyle = estallido.color;
    pincel.lineCap = "round";
    pincel.lineWidth = 2.5;
    // Cada chispa es un trazo que se acorta al apagarse.
    const estela = this.suave ? 0.96 : 0.72 + 0.26 * parte;
    pincel.beginPath();
    for (let i = 0; i < CHISPAS; i += 1) {
      const angulo = (i * 2.39996 + estallido.giro * 6) % (Math.PI * 2);
      const distancia =
        base * estallido.radio * apertura * Math.sqrt((i + 6) / CHISPAS);
      const x = estallido.x * ancho;
      const y = estallido.y * alto + caida;
      const dx = Math.cos(angulo) * distancia;
      const dy = Math.sin(angulo) * distancia;
      pincel.moveTo(x + dx * estela, y + dy * estela);
      pincel.lineTo(x + dx, y + dy);
    }
    pincel.stroke();
  }
}
