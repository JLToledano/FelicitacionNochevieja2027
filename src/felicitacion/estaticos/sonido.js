// Música y efectos. Se crean con el sintetizador del navegador, sin
// archivos de audio, y solo suenan después de tocar un botón.

const VOLUMEN = 2.2;
const CORCHEA = 0.27;
// Segundos de música que se preparan por adelantado.
const ADELANTO = 0.3;

// Notas MIDI, ocho corcheas por compás; el cero es un silencio.
const MELODIA = [
  [76, 0, 79, 0, 84, 0, 79, 76],
  [74, 0, 79, 0, 83, 0, 79, 74],
  [72, 0, 76, 0, 81, 0, 76, 72],
  [69, 0, 72, 0, 77, 76, 74, 72],
  [76, 0, 79, 0, 84, 0, 86, 84],
  [83, 0, 79, 0, 74, 0, 79, 0],
  [81, 0, 77, 0, 72, 0, 77, 81],
  [79, 0, 74, 0, 79, 0, 0, 0],
].flat();
// Nota grave de cada compás.
const BAJO = [48, 55, 57, 53, 48, 55, 53, 55];

const frecuencia = (nota) => 440 * 2 ** ((nota - 69) / 12);

export class Sonido {
  constructor(Contexto = window.AudioContext ?? window.webkitAudioContext) {
    this.Contexto = Contexto;
    this.contexto = null;
    this.activo = true;
    this.corchea = 0;
    this.siguiente = 0;
  }

  /** Enciende el sonido. Debe llamarse al pulsar un botón. */
  despertar() {
    if (!this.contexto && this.Contexto) {
      this.contexto = new this.Contexto();
      this.salida = this.contexto.createGain();
      this.salida.gain.value = this.activo ? VOLUMEN : 0;
      this.salida.connect(this.contexto.destination);
    }
    this.reanudar();
  }

  /** Continúa tras una pausa, como una llamada o un cambio de aplicación. */
  reanudar() {
    if (this.contexto && this.contexto.state !== "running") {
      // Si el navegador no lo permite, el juego sigue sin sonido.
      this.contexto.resume().catch(() => {});
    }
  }

  pausar() {
    this.contexto?.suspend().catch(() => {});
  }

  /** Activa o silencia todo. Devuelve si queda activo. */
  alternar() {
    this.activo = !this.activo;
    this.despertar();
    if (this.contexto) {
      const { currentTime } = this.contexto;
      const volumen = this.activo ? VOLUMEN : 0;
      this.salida.gain.setTargetAtTime(volumen, currentTime, 0.02);
    }
    return this.activo;
  }

  /** Prepara la música que toca en los próximos instantes. */
  actualizar(adelanto = ADELANTO) {
    if (!this.contexto || this.contexto.state === "suspended") {
      return;
    }
    const { currentTime } = this.contexto;
    if (this.siguiente < currentTime) {
      this.siguiente = currentTime + 0.05;
    }
    while (this.siguiente < currentTime + adelanto) {
      this.tocarCorchea(this.corchea, this.siguiente);
      this.corchea = (this.corchea + 1) % MELODIA.length;
      this.siguiente += CORCHEA;
    }
  }

  tocarCorchea(corchea, inicio) {
    const nota = MELODIA[corchea];
    const parte = corchea % 8;
    if (nota) {
      const tono = frecuencia(nota);
      this.nota({ tono, inicio, duracion: 0.34, volumen: 0.075 });
    }
    if (parte % 4 === 0) {
      const grave = BAJO[Math.floor(corchea / 8)] + (parte === 4 ? 7 : 0);
      const tono = frecuencia(grave);
      this.nota({ tono, inicio, duracion: 0.9, volumen: 0.11 });
    }
  }

  salto() {
    this.efecto({ tono: 280, final: 620, duracion: 0.16, volumen: 0.11 });
  }

  choque() {
    this.efecto({
      tono: 190,
      final: 55,
      duracion: 0.32,
      volumen: 0.2,
      onda: "sawtooth",
    });
  }

  estrella() {
    const duracion = 0.14;
    const onda = "triangle";
    this.efecto({ tono: 988, duracion, volumen: 0.17, onda });
    this.efecto({ tono: 1319, duracion, volumen: 0.17, onda, retraso: 0.07 });
  }

  efecto({ retraso = 0, onda = "square", ...opciones }) {
    if (this.contexto?.state === "running") {
      const inicio = this.contexto.currentTime + retraso;
      this.nota({ ...opciones, onda, inicio });
    }
  }

  /** Toca una nota que se apaga poco a poco, sin chasquidos. */
  nota({ tono, final, inicio, duracion, volumen, onda = "triangle" }) {
    const oscilador = this.contexto.createOscillator();
    const intensidad = this.contexto.createGain();
    const fin = inicio + duracion;
    oscilador.type = onda;
    oscilador.frequency.setValueAtTime(tono, inicio);
    if (final) {
      oscilador.frequency.exponentialRampToValueAtTime(final, fin);
    }
    intensidad.gain.setValueAtTime(0, inicio);
    intensidad.gain.linearRampToValueAtTime(volumen, inicio + 0.008);
    intensidad.gain.exponentialRampToValueAtTime(0.0005, fin);
    oscilador.connect(intensidad).connect(this.salida);
    oscilador.start(inicio);
    oscilador.stop(fin);
  }
}
