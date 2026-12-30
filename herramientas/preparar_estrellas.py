"""Extraer del catálogo HYG las estrellas que usa la felicitación.

Solo hace falta ejecutarlo si se cambia de catálogo o de límite:

    python herramientas/preparar_estrellas.py hygdata_v40.csv.gz
"""

import csv
import gzip
import sys
from pathlib import Path

MAGNITUD_MAXIMA = 5.5
DESTINO = (
    Path(__file__).parent.parent
    / "src"
    / "felicitacion"
    / "datos"
    / "estrellas.csv"
)


def main(origen: str) -> None:
    """Guardar las estrellas brillantes, de mayor a menor brillo."""
    with gzip.open(origen, "rt", encoding="utf-8", newline="") as archivo:
        filas = [
            fila
            for fila in csv.DictReader(archivo)
            if fila["proper"] != "Sol"
            and float(fila["mag"]) <= MAGNITUD_MAXIMA
        ]
    filas.sort(key=lambda fila: (float(fila["mag"]), int(fila["id"])))
    with DESTINO.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.writer(archivo, lineterminator="\n")
        escritor.writerow(
            [
                "nombre",
                "constelacion",
                "ascension_recta",
                "declinacion",
                "magnitud",
            ]
        )
        for fila in filas:
            escritor.writerow(
                [
                    fila["proper"],
                    fila["con"],
                    f"{float(fila['ra']) * 15:.5f}",
                    f"{float(fila['dec']):.5f}",
                    f"{float(fila['mag']):.2f}",
                ]
            )
    print(f"{len(filas)} estrellas guardadas en {DESTINO}")


if __name__ == "__main__":
    main(sys.argv[1])
