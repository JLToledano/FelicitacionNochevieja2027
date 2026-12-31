"""Creación de los archivos de la página."""

import json
import re
import shutil
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

from jinja2 import Environment, PackageLoader, StrictUndefined

from felicitacion.cielo import Punto, calcular_cielo, cargar_catalogo
from felicitacion.configuracion import Configuracion
from felicitacion.vista_previa import MEDIDAS, crear_vista_previa

PAQUETE = Path(__file__).parent
ESTATICOS = PAQUETE / "estaticos"
DIBUJOS = PAQUETE / "datos" / "dibujos.json"
MARCA = ".felicitacion"
VISTA_PREVIA = "vista-previa.png"


class DestinoError(ValueError):
    """Indica que no es seguro reemplazar la carpeta de destino."""


def _calcular_estrellas(
    configuracion: Configuracion,
) -> list[Punto]:
    """Calcular el cielo del lugar y la fecha elegidos."""
    return calcular_cielo(
        cargar_catalogo(),
        configuracion.momento,
        configuracion.lugar.latitud,
        configuracion.lugar.longitud,
    )


def _leer_dibujos() -> dict[str, Any]:
    """Leer la paleta, los dibujos y las cifras."""
    return json.loads(DIBUJOS.read_text(encoding="utf-8"))


def datos_pagina(configuracion: Configuracion) -> dict[str, Any]:
    """Preparar los datos que recibe el JavaScript de la página."""
    estrellas = _calcular_estrellas(configuracion)
    return {
        "textos": asdict(configuracion.textos),
        "obstaculos": [asdict(uno) for uno in configuracion.obstaculos],
        "dibujos": _leer_dibujos(),
        "anio": str(configuracion.momento.year),
        "cielo": [asdict(estrella) for estrella in estrellas],
    }


def crear_html(configuracion: Configuracion) -> str:
    """Crear el HTML de la página con los textos escapados."""
    entorno = Environment(
        loader=PackageLoader("felicitacion", "plantillas"),
        autoescape=True,
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    entorno.policies["json.dumps_kwargs"] = {
        "ensure_ascii": False,
        "separators": (",", ":"),
        "sort_keys": True,
    }
    return entorno.get_template("index.html.j2").render(
        sitio=configuracion.sitio,
        textos=configuracion.textos,
        frases=re.split(r"(?<=[.!?…])\s+", configuracion.textos.mensaje_final),
        lugar=configuracion.lugar,
        momento=configuracion.momento,
        vista_previa={
            # WhatsApp solo acepta direcciones completas.
            "url": urljoin(configuracion.sitio.url, VISTA_PREVIA),
            "ancho": MEDIDAS[0],
            "alto": MEDIDAS[1],
        },
        datos=datos_pagina(configuracion),
    )


def generar(configuracion: Configuracion, destino: Path) -> None:
    """Generar la página completa y reemplazar la versión anterior.

    Los archivos se preparan en una carpeta temporal. Si algo falla, la
    página anterior queda intacta.
    """
    destino = destino.resolve()
    _comprobar_destino(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destino.parent) as temporal:
        nueva = Path(temporal) / "nueva"
        shutil.copytree(ESTATICOS, nueva / "estaticos")
        (nueva / "index.html").write_text(
            crear_html(configuracion), encoding="utf-8", newline="\n"
        )
        crear_vista_previa(
            configuracion.momento.year,
            _leer_dibujos(),
            _calcular_estrellas(configuracion),
        ).save(nueva / VISTA_PREVIA, optimize=True)
        (nueva / MARCA).touch()
        if destino.exists():
            anterior = Path(temporal) / "anterior"
            destino.rename(anterior)
            try:
                nueva.rename(destino)
            except OSError:
                anterior.rename(destino)
                raise
        else:
            nueva.rename(destino)


def _comprobar_destino(destino: Path) -> None:
    """Impedir que se borre una carpeta que no creó el generador."""
    if not destino.exists():
        return
    if not destino.is_dir():
        raise DestinoError(f"{destino} no es una carpeta")
    if any(destino.iterdir()) and not (destino / MARCA).is_file():
        raise DestinoError(
            f"{destino} contiene archivos que no creó este programa"
        )
