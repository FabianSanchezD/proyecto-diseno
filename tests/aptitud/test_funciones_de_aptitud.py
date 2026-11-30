"""Cada funcion de aptitud se prueba dos veces:

1. El codigo real la cumple (si no, el build falla).
2. Se le planta una violacion a proposito y se exige que la encuentre.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from aptitud.__main__ import main
from aptitud.reglas import verificar_dominio_sin_io, verificar_regla_de_dependencias

PAQUETE_REAL = Path(__file__).resolve().parents[2] / "src" / "compulab"


def paquete_falso(tmp_path: Path, archivos: dict[str, str]) -> Path:
    raiz = tmp_path / "compulab"
    for capa in ("dominio", "aplicacion", "infraestructura"):
        (raiz / capa).mkdir(parents=True)
        (raiz / capa / "__init__.py").write_text("")
    (raiz / "__init__.py").write_text("")
    for ruta, contenido in archivos.items():
        (raiz / ruta).write_text(contenido)
    return raiz


# Funcion 1: regla de dependencias entre capas


def test_el_codigo_real_respeta_la_regla_de_dependencias() -> None:
    assert verificar_regla_de_dependencias(PAQUETE_REAL) == []


def test_detecta_dominio_que_importa_infraestructura(tmp_path: Path) -> None:
    raiz = paquete_falso(
        tmp_path,
        {"dominio/malo.py": "from compulab.infraestructura.db import Conexion\n"},
    )

    (violacion,) = verificar_regla_de_dependencias(raiz)
    assert violacion.archivo.name == "malo.py"
    assert "dominio no puede depender de infraestructura" in violacion.detalle


def test_detecta_aplicacion_que_importa_infraestructura_con_import_relativo(
    tmp_path: Path,
) -> None:
    raiz = paquete_falso(
        tmp_path, {"aplicacion/caso.py": "from ..infraestructura import algo\n"}
    )

    (violacion,) = verificar_regla_de_dependencias(raiz)
    assert "aplicacion no puede depender de infraestructura" in violacion.detalle


def test_permite_infraestructura_que_importa_dominio(tmp_path: Path) -> None:
    raiz = paquete_falso(
        tmp_path, {"infraestructura/repo.py": "import compulab.dominio.turno\n"}
    )

    assert verificar_regla_de_dependencias(raiz) == []


# Funcion 2: dominio sin entrada y salida


def test_el_dominio_real_no_hace_entrada_y_salida() -> None:
    assert verificar_dominio_sin_io(PAQUETE_REAL) == []


@pytest.mark.parametrize(
    ("codigo", "esperado"),
    [
        ("from datetime import datetime\nx = datetime.now()\n", "reloj"),
        ("import os\n", "importa os"),
        ("import psycopg2\n", "importa psycopg2"),
        ("datos = open('x.txt').read()\n", "open()"),
    ],
    ids=["reloj", "sistema-operativo", "base-de-datos", "archivo"],
)
def test_detecta_entrada_y_salida_plantada_en_el_dominio(
    tmp_path: Path, codigo: str, esperado: str
) -> None:
    raiz = paquete_falso(tmp_path, {"dominio/malo.py": codigo})

    violaciones = verificar_dominio_sin_io(raiz)
    assert any(esperado in v.detalle for v in violaciones)


# El build: python -m aptitud devuelve codigo de salida distinto de cero


def test_el_build_pasa_con_el_codigo_real(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(PAQUETE_REAL)]) == 0


def test_el_build_falla_con_una_violacion(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    raiz = paquete_falso(tmp_path, {"dominio/malo.py": "import compulab.aplicacion\n"})

    assert main([str(raiz)]) == 1
    assert "violacion" in capsys.readouterr().out
