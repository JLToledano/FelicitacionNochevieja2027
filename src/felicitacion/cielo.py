"""Cálculo del cielo visible desde un lugar en un momento dado.

Los algoritmos siguen a Jean Meeus, *Astronomical Algorithms*. No se
corrigen el movimiento propio, la nutación, la aberración ni la
refracción, que apenas se aprecian en un dibujo.
"""

import csv
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from importlib.resources import files
from math import asin, atan2, cos, degrees, hypot, radians, sin, tan

J2000 = datetime(2000, 1, 1, 12, tzinfo=UTC)
DIAS_POR_SIGLO = 36525

# Encuadre: mira al sur y abarca 80 grados de alto.
ACIMUT_CENTRO = 180.0
ALTURA_CENTRO = 45.0
SEMIALTURA = 40.0
# Anchura máxima respecto a la altura; basta para pantallas apaisadas.
PROPORCION_MAXIMA = 2.0


@dataclass(frozen=True, slots=True)
class Estrella:
    """Estrella del catálogo, con coordenadas J2000 en grados."""

    nombre: str
    constelacion: str
    ascension_recta: float
    declinacion: float
    magnitud: float


@dataclass(frozen=True, slots=True)
class Punto:
    """Estrella situada en el encuadre.

    El origen es el centro. ``x`` crece hacia la derecha, que es el
    oeste, e ``y`` crece hacia arriba. Los bordes superior e inferior
    están en 1 y -1.
    """

    x: float
    y: float
    magnitud: float


def cargar_catalogo() -> tuple[Estrella, ...]:
    """Leer las estrellas incluidas en el programa."""
    ruta = files("felicitacion") / "datos" / "estrellas.csv"
    with ruta.open(encoding="utf-8", newline="") as archivo:
        return tuple(
            Estrella(
                nombre=fila["nombre"],
                constelacion=fila["constelacion"],
                ascension_recta=float(fila["ascension_recta"]),
                declinacion=float(fila["declinacion"]),
                magnitud=float(fila["magnitud"]),
            )
            for fila in csv.DictReader(archivo)
        )


def posicion_horizontal(
    estrella: Estrella, momento: datetime, latitud: float, longitud: float
) -> tuple[float, float]:
    """Calcular la altura y el acimut de una estrella, en grados.

    El acimut se mide desde el norte hacia el este. La longitud es
    positiva hacia el este.
    """
    dias = (momento - J2000) / timedelta(days=1)
    ascension_recta, declinacion = _precesion(
        radians(estrella.ascension_recta),
        radians(estrella.declinacion),
        dias / DIAS_POR_SIGLO,
    )
    angulo_horario = (
        radians(_tiempo_sidereo(dias) + longitud) - ascension_recta
    )
    phi = radians(latitud)
    seno_altura = sin(phi) * sin(declinacion) + cos(phi) * cos(
        declinacion
    ) * cos(angulo_horario)
    acimut = atan2(
        -cos(declinacion) * sin(angulo_horario),
        cos(phi) * sin(declinacion)
        - sin(phi) * cos(declinacion) * cos(angulo_horario),
    )
    altura = asin(max(-1.0, min(1.0, seno_altura)))
    return degrees(altura), degrees(acimut) % 360


def proyectar(altura: float, acimut: float) -> tuple[float, float]:
    """Proyectar una posición del cielo sobre el encuadre.

    Usa la proyección estereográfica, que conserva las formas.
    """
    alt = radians(altura)
    centro = radians(ALTURA_CENTRO)
    giro = radians(acimut - ACIMUT_CENTRO)
    coseno = sin(centro) * sin(alt) + cos(centro) * cos(alt) * cos(giro)
    escala = 1 / ((1 + coseno) * tan(radians(SEMIALTURA) / 2))
    x = escala * cos(alt) * sin(giro)
    y = escala * (cos(centro) * sin(alt) - sin(centro) * cos(alt) * cos(giro))
    return x, y


def calcular_cielo(
    catalogo: Iterable[Estrella],
    momento: datetime,
    latitud: float,
    longitud: float,
) -> tuple[Punto, ...]:
    """Situar en el encuadre las estrellas visibles."""
    puntos = []
    for estrella in catalogo:
        altura, acimut = posicion_horizontal(
            estrella, momento, latitud, longitud
        )
        if altura <= 0:
            continue
        x, y = proyectar(altura, acimut)
        if abs(x) <= PROPORCION_MAXIMA and abs(y) <= 1:
            puntos.append(Punto(round(x, 4), round(y, 4), estrella.magnitud))
    return tuple(puntos)


def _tiempo_sidereo(dias: float) -> float:
    """Devolver el tiempo sidéreo medio de Greenwich, en grados."""
    siglos = dias / DIAS_POR_SIGLO
    return (
        280.46061837 + 360.98564736629 * dias + 0.000387933 * siglos**2
    ) % 360


def _precesion(
    ascension_recta: float, declinacion: float, siglos: float
) -> tuple[float, float]:
    """Llevar unas coordenadas J2000 a otra fecha, en radianes."""
    zeta = _segundos(2306.2181, 0.30188, 0.017998, siglos)
    zeta_final = _segundos(2306.2181, 1.09468, 0.018203, siglos)
    theta = _segundos(2004.3109, -0.42665, -0.041833, siglos)
    giro = ascension_recta + zeta
    a = cos(declinacion) * sin(giro)
    b = cos(theta) * cos(declinacion) * cos(giro) - sin(theta) * sin(
        declinacion
    )
    c = sin(theta) * cos(declinacion) * cos(giro) + cos(theta) * sin(
        declinacion
    )
    return atan2(a, b) + zeta_final, atan2(c, hypot(a, b))


def _segundos(
    lineal: float, cuadratico: float, cubico: float, siglos: float
) -> float:
    """Evaluar un polinomio en segundos de arco y pasarlo a radianes."""
    segundos = ((cubico * siglos + cuadratico) * siglos + lineal) * siglos
    return radians(segundos / 3600)
