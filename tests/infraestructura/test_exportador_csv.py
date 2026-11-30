"""Adaptador del archivo para Becas (usa una carpeta temporal, no la red)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from pathlib import Path

import pytest

from compulab.dominio.asistente import Categoria
from compulab.dominio.cierre import CierreMensual, LineaDePago
from compulab.dominio.tiempo import Periodo
from compulab.infraestructura.exportador_csv import ExportadorBecasCsv


def cierre() -> CierreMensual:
    linea = LineaDePago(
        "ana", "2024001", "Ana", Categoria.A,
        Decimal("3.5"), Decimal("5"), Decimal("0"), Decimal("22000"),
    )
    return CierreMensual(Periodo(2026, 11), [linea], [], datetime(2026, 12, 1, 6, 0))


def test_escribe_csv_separado_por_punto_y_coma(tmp_path: Path) -> None:
    ruta = Path(ExportadorBecasCsv(tmp_path).exportar(cierre()))

    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert ruta.name == "becas-2026-11.csv"
    assert lineas[0].startswith("periodo;carne;nombre")
    assert lineas[1] == "2026-11;2024001;Ana;A;3.50;5.00;0.00;22000.00"


def test_no_sobrescribe_un_mes_ya_exportado(tmp_path: Path) -> None:
    exportador = ExportadorBecasCsv(tmp_path)
    exportador.exportar(cierre())

    with pytest.raises(FileExistsError):
        exportador.exportar(cierre())
