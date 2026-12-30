"""Creación de los archivos de la página."""

import json
import re
import shutil
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any

from jinja2 import Environment, PackageLoader, StrictUndefined

from felicitacion.cielo import calcular_cielo, cargar_catalogo
from felicitacion.configuracion import Configuracion

PAQUETE = Path(__file__).parent
ESTATICOS = PAQUETE / "estaticos"
DIBUJOS = PAQUETE / "datos" / "dibujos.json"
MARCA = ".felicitacion"


class DestinoError(ValueError):
    """Indica que no es seguro reemplazar la carpeta de destino."""


def datos_pagina(configuracion: Configuracion) -> dict[str, Any]:
    """Preparar los datos que recibe el JavaScript de la página."""
    estrellas = calcular_cielo(
        cargar_catalogo(),
        configuracion.momento,
        configuracion.lugar.latitud,
        configuracion.lugar.longitud,
    )
    return {
        "textos": asdict(configuracion.textos),
        "obstaculos": [asdict(uno) for uno in configuracion.obstaculos],
        "dibujos": json.loads(DIBUJOS.read_text(encoding="utf-8")),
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
