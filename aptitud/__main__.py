"""Ejecuta todas las funciones de aptitud y falla el build si alguna encuentra algo.

Uso: python -m aptitud [ruta del paquete]   (por defecto src/compulab)
"""

from __future__ import annotations

import sys
from pathlib import Path

from aptitud.reglas import FUNCIONES_DE_APTITUD


def main(argumentos: list[str]) -> int:
    raiz = Path(argumentos[0]) if argumentos else Path("src/compulab")
    total = 0
    for nombre, funcion in FUNCIONES_DE_APTITUD.items():
        violaciones = funcion(raiz)
        estado = "OK" if not violaciones else f"{len(violaciones)} violacion(es)"
        print(f"[aptitud] {nombre}: {estado}")
        for violacion in violaciones:
            print(f"    {violacion}")
        total += len(violaciones)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
