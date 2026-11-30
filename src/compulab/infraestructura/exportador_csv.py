"""Archivo para Becas en CSV separado por punto y coma, UTF-8."""

from __future__ import annotations

import csv
from pathlib import Path

from compulab.dominio.cierre import CierreMensual


class ExportadorBecasCsv:
    def __init__(self, carpeta: Path) -> None:
        self._carpeta = carpeta

    def exportar(self, cierre: CierreMensual) -> str:
        self._carpeta.mkdir(parents=True, exist_ok=True)
        ruta = self._carpeta / f"becas-{cierre.periodo}.csv"
        if ruta.exists():
            # Un mes cerrado no se vuelve a generar.
            raise FileExistsError(f"ya existe {ruta.name}")
        with ruta.open("w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerows(cierre.filas_para_becas())
        return str(ruta)
