"""Lectura y validación del archivo de configuración."""

import tomllib
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

NUMERO_OBSTACULOS = 6
DIBUJOS = frozenset(
    {"libretos", "mancuerna", "taza", "papeles", "mascaras", "muro"}
)


class ConfiguracionError(ValueError):
    """Indica qué campo de la configuración hay que corregir."""

    def __init__(self, campo: str, motivo: str) -> None:
        """Guardar el campo erróneo y el motivo."""
        self.campo = campo
        super().__init__(f"{campo}: {motivo}")


@dataclass(frozen=True, slots=True)
class Sitio:
    """Datos de la página que se muestran al compartirla."""

    titulo: str
    descripcion: str
    url: str


@dataclass(frozen=True, slots=True)
class Textos:
    """Textos que lee el destinatario."""

    inicio: str
    instrucciones: str
    mensaje_final: str


@dataclass(frozen=True, slots=True)
class Lugar:
    """Lugar desde el que se observa el cielo, en grados."""

    nombre: str
    latitud: float
    longitud: float


@dataclass(frozen=True, slots=True)
class Obstaculo:
    """Obstáculo del juego y frase que se muestra al tropezar."""

    texto: str
    dibujo: str
    frase: str


@dataclass(frozen=True, slots=True)
class Configuracion:
    """Configuración completa y validada."""

    sitio: Sitio
    textos: Textos
    lugar: Lugar
    momento: datetime
    obstaculos: tuple[Obstaculo, ...]


def cargar(ruta: Path) -> Configuracion:
    """Leer y validar la configuración guardada en ``ruta``."""
    try:
        datos = tomllib.loads(ruta.read_text(encoding="utf-8"))
    except OSError as error:
        raise ConfiguracionError(
            str(ruta), "no se puede leer el archivo"
        ) from error
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ConfiguracionError(
            str(ruta), f"no es un TOML válido ({error})"
        ) from error
    return validar(datos)


def validar(datos: dict[str, Any]) -> Configuracion:
    """Convertir los datos del TOML en una configuración válida."""
    sitio = _seccion(datos, "sitio")
    textos = _seccion(datos, "textos")
    lugar = _seccion(datos, "lugar")
    return Configuracion(
        sitio=Sitio(
            titulo=_texto(sitio, "sitio", "titulo"),
            descripcion=_texto(sitio, "sitio", "descripcion"),
            url=_url(sitio),
        ),
        textos=Textos(
            inicio=_texto(textos, "textos", "inicio"),
            instrucciones=_texto(textos, "textos", "instrucciones"),
            mensaje_final=_texto(textos, "textos", "mensaje_final"),
        ),
        lugar=Lugar(
            nombre=_texto(lugar, "lugar", "nombre"),
            latitud=_grados(lugar, "latitud", 90),
            longitud=_grados(lugar, "longitud", 180),
        ),
        momento=_momento(_seccion(datos, "momento")),
        obstaculos=_obstaculos(datos),
    )


def _seccion(datos: dict[str, Any], nombre: str) -> dict[str, Any]:
    seccion = datos.get(nombre)
    if not isinstance(seccion, dict):
        raise ConfiguracionError(nombre, f"falta la sección [{nombre}]")
    return seccion


def _texto(seccion: dict[str, Any], prefijo: str, clave: str) -> str:
    valor = seccion.get(clave)
    if not isinstance(valor, str) or not valor.strip():
        raise ConfiguracionError(
            f"{prefijo}.{clave}", "debe ser un texto no vacío"
        )
    return valor.strip()


def _url(sitio: dict[str, Any]) -> str:
    url = _texto(sitio, "sitio", "url")
    try:
        partes = urlsplit(url)
        valida = partes.scheme == "https" and bool(partes.hostname)
    except ValueError:
        valida = False
    if not valida:
        raise ConfiguracionError(
            "sitio.url", "debe ser una dirección que empiece por https://"
        )
    return url.rstrip("/") + "/"


def _grados(lugar: dict[str, Any], clave: str, limite: int) -> float:
    valor = lugar.get(clave)
    es_numero = isinstance(valor, int | float) and not isinstance(valor, bool)
    if not es_numero or not -limite <= valor <= limite:
        raise ConfiguracionError(
            f"lugar.{clave}", f"debe ser un número entre -{limite} y {limite}"
        )
    return float(valor)


def _momento(seccion: dict[str, Any]) -> datetime:
    fecha = seccion.get("fecha")
    if not isinstance(fecha, datetime) or fecha.tzinfo is None:
        raise ConfiguracionError(
            "momento.fecha",
            "debe incluir fecha, hora y diferencia con UTC, por ejemplo "
            "2027-01-01T00:00:00+01:00",
        )
    return fecha


def _obstaculos(datos: dict[str, Any]) -> tuple[Obstaculo, ...]:
    lista = datos.get("obstaculos")
    if not isinstance(lista, list) or len(lista) != NUMERO_OBSTACULOS:
        raise ConfiguracionError(
            "obstaculos", f"debe haber exactamente {NUMERO_OBSTACULOS}"
        )
    return tuple(
        _obstaculo(datos_obstaculo, posicion)
        for posicion, datos_obstaculo in enumerate(lista, start=1)
    )


def _obstaculo(datos: Any, posicion: int) -> Obstaculo:
    prefijo = f"obstaculos[{posicion}]"
    if not isinstance(datos, dict):
        raise ConfiguracionError(prefijo, "debe ser una sección")
    dibujo = _texto(datos, prefijo, "dibujo")
    if dibujo not in DIBUJOS:
        opciones = ", ".join(sorted(DIBUJOS))
        raise ConfiguracionError(
            f"{prefijo}.dibujo", f"debe ser uno de estos: {opciones}"
        )
    return Obstaculo(
        texto=_texto(datos, prefijo, "texto"),
        dibujo=dibujo,
        frase=_texto(datos, prefijo, "frase"),
    )
