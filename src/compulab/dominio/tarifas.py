"""Tarifas por categoria y recargo.

Soporte las cambia casi cada semestre y casi nunca con tiempo, asi que no
viven en el codigo: son datos con fecha de vigencia.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Iterable, Mapping

from compulab.dominio.asistente import Categoria
from compulab.dominio.errores import DatoInvalido, TarifarioNoDefinido

_CIEN = Decimal(100)


def _a_decimal(valor: object, que: str) -> Decimal:
    try:
        return Decimal(str(valor))
    except InvalidOperation as error:
        raise DatoInvalido(f"{que} debe ser un numero") from error


class Tarifario:
    """Tarifas y porcentaje de recargo vigentes a partir de una fecha."""

    __slots__ = ("_vigente_desde", "_tarifas", "_recargo_porcentaje")

    def __init__(
        self,
        vigente_desde: date,
        tarifas: Mapping[Categoria, Decimal | int | str],
        recargo_porcentaje: Decimal | int | str,
    ) -> None:
        if not isinstance(vigente_desde, date):
            raise DatoInvalido("el tarifario tiene fecha de vigencia")
        faltantes = set(Categoria) - set(tarifas)
        if faltantes:
            nombres = ", ".join(sorted(c.value for c in faltantes))
            raise DatoInvalido(f"falta la tarifa de la categoria {nombres}")
        convertidas = {c: _a_decimal(v, "la tarifa") for c, v in tarifas.items()}
        if any(v <= 0 for v in convertidas.values()):
            raise DatoInvalido("las tarifas son mayores que cero")
        recargo = _a_decimal(recargo_porcentaje, "el recargo")
        if recargo < 0:
            raise DatoInvalido("el recargo no puede ser negativo")
        self._vigente_desde = vigente_desde
        self._tarifas = convertidas
        self._recargo_porcentaje = recargo

    @property
    def vigente_desde(self) -> date:
        return self._vigente_desde

    @property
    def recargo_porcentaje(self) -> Decimal:
        return self._recargo_porcentaje

    def tarifa_base(self, categoria: Categoria) -> Decimal:
        return self._tarifas[categoria]

    def tarifa_con_recargo(self, categoria: Categoria) -> Decimal:
        return self._tarifas[categoria] * (1 + self._recargo_porcentaje / _CIEN)


class CatalogoDeTarifas:
    """Historial de tarifarios; responde cual aplica en una fecha."""

    __slots__ = ("_tarifarios",)

    def __init__(self, tarifarios: Iterable[Tarifario]) -> None:
        ordenados = sorted(tarifarios, key=lambda t: t.vigente_desde)
        fechas = [t.vigente_desde for t in ordenados]
        if len(set(fechas)) != len(fechas):
            raise DatoInvalido("dos tarifarios no pueden empezar el mismo dia")
        self._tarifarios = tuple(ordenados)

    def vigente_en(self, fecha: date) -> Tarifario:
        candidatos = [t for t in self._tarifarios if t.vigente_desde <= fecha]
        if not candidatos:
            raise TarifarioNoDefinido(f"no hay tarifas vigentes el {fecha.isoformat()}")
        return candidatos[-1]
