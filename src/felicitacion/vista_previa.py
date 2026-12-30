"""Imagen que acompaña al enlace al compartirlo en WhatsApp."""

import random
from collections.abc import Iterable
from typing import Any

from PIL import Image, ImageColor, ImageDraw

from felicitacion.cielo import Punto

MEDIDAS = (1200, 630)
# Se dibuja en pequeño y se amplía para que los píxeles sean nítidos.
AMPLIACION = 5
ANCHO = MEDIDAS[0] // AMPLIACION
ALTO = MEDIDAS[1] // AMPLIACION
SUELO = 112
DEGRADADO = ("#0b1030", "#27306b", "#5b3f7d")
PASO_CIFRA = 5
ARRIBA_CIFRAS = 9


def crear_vista_previa(
    anio: int, dibujos: dict[str, Any], estrellas: Iterable[Punto]
) -> Image.Image:
    """Dibujar a Pichu saltando bajo el año nuevo.

    WhatsApp puede recortar la imagen y mostrar solo el cuadrado
    central, así que Pichu y el año caben dentro de él.
    """
    imagen = _fondo()
    _pintar_estrellas(imagen, estrellas)
    _pintar_ciudad(imagen)
    _pintar_anio(imagen, str(anio), dibujos)
    _pegar(imagen, _dibujo(dibujos, "taza"), 32, SUELO)
    _pegar(imagen, _dibujo(dibujos, "mascaras"), 210, SUELO)
    _pegar(imagen, _dibujo(dibujos, "pichu_salto"), ANCHO // 2, SUELO - 5)
    ampliada = imagen.resize(MEDIDAS, Image.Resampling.NEAREST)
    return ampliada.quantize(128, dither=Image.Dither.NONE)


def _fondo() -> Image.Image:
    """Crear el degradado del cielo y el suelo."""
    imagen = Image.new("RGB", (ANCHO, ALTO))
    pincel = ImageDraw.Draw(imagen)
    colores = [ImageColor.getrgb(color) for color in DEGRADADO]
    for y in range(SUELO):
        tramo, parte = divmod(y * 2 / SUELO, 1)
        inicio, final = colores[int(tramo)], colores[int(tramo) + 1]
        color = tuple(
            round(a + (b - a) * parte)
            for a, b in zip(inicio, final, strict=True)
        )
        pincel.line((0, y, ANCHO, y), fill=color)
    pincel.rectangle((0, SUELO, ANCHO, ALTO), fill="#0d1230")
    pincel.line((0, SUELO, ANCHO, SUELO), fill="#4a5287")
    return imagen


def _pintar_estrellas(imagen: Image.Image, estrellas: Iterable[Punto]) -> None:
    """Situar las estrellas reales más brillantes."""
    pincel = ImageDraw.Draw(imagen)
    for estrella in estrellas:
        if estrella.magnitud <= 4.5:
            x = round(ANCHO / 2 + estrella.x * ALTO / 2)
            y = round(ALTO / 2 - estrella.y * ALTO / 2)
            color = "#ffffff" if estrella.magnitud < 2.5 else "#8d97cc"
            if y < SUELO:
                pincel.point((x, y), fill=color)


def _pintar_ciudad(imagen: Image.Image) -> None:
    """Dibujar edificios que son iguales en cada generación."""
    azar = random.Random(2027)
    pincel = ImageDraw.Draw(imagen)
    x = 0
    while x < ANCHO:
        ancho, alto = azar.randint(16, 28), azar.randint(18, 48)
        arriba = SUELO - alto
        pincel.rectangle((x, arriba, x + ancho - 2, SUELO - 1), "#161d47")
        for fila in range(arriba + 4, SUELO - 5, 7):
            for columna in range(x + 3, x + ancho - 4, 6):
                if azar.random() < 0.3:
                    pincel.rectangle(
                        (columna, fila, columna + 1, fila + 2), "#c9a24a"
                    )
        x += ancho


def _pintar_anio(
    imagen: Image.Image, anio: str, dibujos: dict[str, Any]
) -> None:
    """Escribir el año con las mismas cifras que forma el cielo."""
    pincel = ImageDraw.Draw(imagen)
    izquierda = (ANCHO - (len(anio) * 6 - 1) * PASO_CIFRA) // 2
    for posicion, cifra in enumerate(anio):
        for fila, puntos in enumerate(dibujos["cifras"][int(cifra)]):
            for columna, punto in enumerate(puntos):
                if punto == "#":
                    x = izquierda + (posicion * 6 + columna) * PASO_CIFRA
                    y = ARRIBA_CIFRAS + fila * PASO_CIFRA
                    pincel.rectangle((x, y, x + 3, y + 3), "#f7c948")
                    pincel.point((x + 1, y + 1), "#fff6d6")


def _dibujo(dibujos: dict[str, Any], nombre: str) -> Image.Image:
    """Convertir un dibujo de texto en una imagen al doble de tamaño."""
    filas = dibujos["imagenes"][nombre]
    imagen = Image.new("RGBA", (len(filas[0]), len(filas)))
    for y, fila in enumerate(filas):
        for x, letra in enumerate(fila):
            if letra != ".":
                color = ImageColor.getrgb(dibujos["paleta"][letra])
                imagen.putpixel((x, y), (*color, 255))
    return imagen.resize(
        (imagen.width * 2, imagen.height * 2), Image.Resampling.NEAREST
    )


def _pegar(
    imagen: Image.Image, dibujo: Image.Image, centro: int, base: int
) -> None:
    """Colocar un dibujo según el centro de su base."""
    lugar = (centro - dibujo.width // 2, base - dibujo.height)
    imagen.paste(dibujo, lugar, dibujo)
