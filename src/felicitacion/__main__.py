"""Entrada del programa desde la línea de comandos."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from felicitacion.configuracion import ConfiguracionError, cargar
from felicitacion.generador import DestinoError, generar


def main(argumentos: Sequence[str] | None = None) -> int:
    """Generar la página y devolver el código de salida."""
    analizador = argparse.ArgumentParser(
        prog="felicitacion",
        description="Genera la felicitación de Nochevieja.",
    )
    analizador.add_argument(
        "--config",
        type=Path,
        default=Path("config/felicitacion.toml"),
        help="archivo de configuración (por defecto: %(default)s)",
    )
    analizador.add_argument(
        "--salida",
        type=Path,
        default=Path("dist"),
        help="carpeta de la página generada (por defecto: %(default)s)",
    )
    opciones = analizador.parse_args(argumentos)
    try:
        generar(cargar(opciones.config), opciones.salida)
    except ConfiguracionError as error:
        print(f"Error en la configuración. {error}", file=sys.stderr)
        return 1
    except (DestinoError, OSError) as error:
        print(f"No se pudo generar la página. {error}", file=sys.stderr)
        return 1
    print(f"Página generada en {opciones.salida.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
