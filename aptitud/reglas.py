"""Funciones de aptitud: verifican propiedades del diseno sobre el codigo.

1. Regla de dependencias entre capas:
       dominio  <-  aplicacion  <-  infraestructura
   El dominio no importa nada de las otras capas; la aplicacion no importa
   infraestructura.
2. Dominio sin entrada y salida: el dominio no importa modulos de red,
   archivos, procesos o base de datos, ni lee el reloj del sistema.

Se ejecutan en el build con `python -m aptitud` y desde las pruebas.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

CAPAS = ("dominio", "aplicacion", "infraestructura")

DEPENDENCIAS_PERMITIDAS = {
    "dominio": {"dominio"},
    "aplicacion": {"dominio", "aplicacion"},
    "infraestructura": {"dominio", "aplicacion", "infraestructura"},
}

MODULOS_DE_IO = frozenset(
    {
        "os", "io", "pathlib", "shutil", "tempfile", "glob", "socket", "ssl",
        "http", "urllib", "requests", "httpx", "subprocess", "sqlite3",
        "psycopg", "psycopg2", "sqlalchemy", "asyncpg", "time", "random",
        "logging", "smtplib", "zoneinfo",
    }
)
LLAMADAS_AL_RELOJ = frozenset({"now", "today", "utcnow"})
FUNCIONES_DE_IO = frozenset({"open", "print", "input"})


@dataclass(frozen=True)
class Violacion:
    archivo: Path
    linea: int
    detalle: str

    def __str__(self) -> str:
        return f"{self.archivo}:{self.linea}: {self.detalle}"


def _modulo_de(archivo: Path, raiz_paquete: Path) -> list[str]:
    relativo = archivo.relative_to(raiz_paquete.parent).with_suffix("")
    partes = list(relativo.parts)
    if partes[-1] == "__init__":
        partes.pop()
    return partes


def _importaciones(archivo: Path, raiz_paquete: Path) -> list[tuple[int, str]]:
    arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
    modulo = _modulo_de(archivo, raiz_paquete)
    es_paquete = archivo.name == "__init__.py"
    encontradas: list[tuple[int, str]] = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            encontradas.extend((nodo.lineno, alias.name) for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom):
            if nodo.level:
                base = modulo if es_paquete else modulo[:-1]
                base = base[: len(base) - (nodo.level - 1)]
                nombre = ".".join(base + ([nodo.module] if nodo.module else []))
            else:
                nombre = nodo.module or ""
            encontradas.append((nodo.lineno, nombre))
    return encontradas


def _capa_de(partes: list[str], paquete: str) -> str | None:
    if len(partes) >= 2 and partes[0] == paquete and partes[1] in CAPAS:
        return partes[1]
    return None


def verificar_regla_de_dependencias(raiz_paquete: Path) -> list[Violacion]:
    """Recorre el paquete y reporta cada importacion que cruza capas al reves."""
    paquete = raiz_paquete.name
    violaciones: list[Violacion] = []
    for archivo in sorted(raiz_paquete.rglob("*.py")):
        capa = _capa_de(_modulo_de(archivo, raiz_paquete), paquete)
        if capa is None:
            continue
        for linea, importado in _importaciones(archivo, raiz_paquete):
            destino = _capa_de(importado.split("."), paquete)
            if destino is not None and destino not in DEPENDENCIAS_PERMITIDAS[capa]:
                violaciones.append(
                    Violacion(archivo, linea, f"{capa} no puede depender de {destino} ({importado})")
                )
    return violaciones


def verificar_dominio_sin_io(raiz_paquete: Path) -> list[Violacion]:
    """El dominio no toca red, archivos, procesos, base de datos ni el reloj."""
    raiz_dominio = raiz_paquete / "dominio"
    violaciones: list[Violacion] = []
    for archivo in sorted(raiz_dominio.rglob("*.py")):
        for linea, importado in _importaciones(archivo, raiz_paquete):
            if importado.split(".")[0] in MODULOS_DE_IO:
                violaciones.append(Violacion(archivo, linea, f"el dominio importa {importado}"))
        arbol = ast.parse(archivo.read_text(encoding="utf-8"), filename=str(archivo))
        for nodo in ast.walk(arbol):
            if not isinstance(nodo, ast.Call):
                continue
            funcion = nodo.func
            if isinstance(funcion, ast.Attribute) and funcion.attr in LLAMADAS_AL_RELOJ:
                violaciones.append(
                    Violacion(archivo, nodo.lineno, f"el dominio lee el reloj con .{funcion.attr}()")
                )
            elif isinstance(funcion, ast.Name) and funcion.id in FUNCIONES_DE_IO:
                violaciones.append(
                    Violacion(archivo, nodo.lineno, f"el dominio hace entrada o salida con {funcion.id}()")
                )
    return violaciones


FUNCIONES_DE_APTITUD = {
    "regla de dependencias entre capas": verificar_regla_de_dependencias,
    "dominio sin entrada y salida": verificar_dominio_sin_io,
}
