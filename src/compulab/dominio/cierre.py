"""Cierre mensual: consolidacion de horas y calculo de pago."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Callable, Iterable, Mapping

from compulab.dominio.asistente import Asistente, Categoria
from compulab.dominio.errores import DatoInvalido, RecursoNoEncontrado
from compulab.dominio.tarifas import Tarifario
from compulab.dominio.tiempo import Periodo, Semana
from compulab.dominio.turno import Turno

_CENTIMOS = Decimal("0.01")

ENCABEZADO_BECAS = (
    "periodo",
    "carne",
    "nombre",
    "categoria",
    "horas_base",
    "horas_recargo",
    "horas_no_pagadas",
    "monto",
)


def redondear(valor: Decimal) -> Decimal:
    return valor.quantize(_CENTIMOS, rounding=ROUND_HALF_UP)


class Incidencia:
    """Algo que el coordinador de soporte tiene que saber del cierre."""

    __slots__ = ("_asistente_id", "_turno_id", "_descripcion")

    def __init__(self, asistente_id: str, turno_id: str | None, descripcion: str) -> None:
        if not asistente_id or not descripcion:
            raise DatoInvalido("una incidencia dice de quien y que paso")
        self._asistente_id = asistente_id
        self._turno_id = turno_id
        self._descripcion = descripcion

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def turno_id(self) -> str | None:
        return self._turno_id

    @property
    def descripcion(self) -> str:
        return self._descripcion


class LineaDePago:
    __slots__ = (
        "_asistente_id",
        "_carne",
        "_nombre",
        "_categoria",
        "_horas_base",
        "_horas_recargo",
        "_horas_no_pagadas",
        "_monto",
    )

    def __init__(
        self,
        asistente_id: str,
        carne: str,
        nombre: str,
        categoria: Categoria,
        horas_base: Decimal,
        horas_recargo: Decimal,
        horas_no_pagadas: Decimal,
        monto: Decimal,
    ) -> None:
        if not asistente_id or not carne or not nombre:
            raise DatoInvalido("la linea identifica al asistente")
        if not isinstance(categoria, Categoria):
            raise DatoInvalido("categoria desconocida")
        for valor in (horas_base, horas_recargo, horas_no_pagadas, monto):
            if valor < 0:
                raise DatoInvalido("horas y montos no pueden ser negativos")
        self._asistente_id = asistente_id
        self._carne = carne
        self._nombre = nombre
        self._categoria = categoria
        self._horas_base = redondear(horas_base)
        self._horas_recargo = redondear(horas_recargo)
        self._horas_no_pagadas = redondear(horas_no_pagadas)
        self._monto = redondear(monto)

    @property
    def asistente_id(self) -> str:
        return self._asistente_id

    @property
    def carne(self) -> str:
        return self._carne

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def categoria(self) -> Categoria:
        return self._categoria

    @property
    def horas_base(self) -> Decimal:
        return self._horas_base

    @property
    def horas_recargo(self) -> Decimal:
        return self._horas_recargo

    @property
    def horas_no_pagadas(self) -> Decimal:
        return self._horas_no_pagadas

    @property
    def horas_pagadas(self) -> Decimal:
        return self._horas_base + self._horas_recargo

    @property
    def monto(self) -> Decimal:
        return self._monto


class CierreMensual:
    """Resultado inmutable del cierre. Un mes cerrado no se corrige."""

    __slots__ = ("_periodo", "_lineas", "_incidencias", "_cerrado_en")

    def __init__(
        self,
        periodo: Periodo,
        lineas: Iterable[LineaDePago],
        incidencias: Iterable[Incidencia],
        cerrado_en: datetime,
    ) -> None:
        if not isinstance(periodo, Periodo):
            raise DatoInvalido("el cierre es de un periodo")
        if not periodo.ya_termino(cerrado_en.date()):
            raise DatoInvalido("no se cierra un mes antes de que termine")
        lineas_t = tuple(lineas)
        ids = [linea.asistente_id for linea in lineas_t]
        if len(set(ids)) != len(ids):
            raise DatoInvalido("una sola linea por asistente")
        self._periodo = periodo
        self._lineas = lineas_t
        self._incidencias = tuple(incidencias)
        self._cerrado_en = cerrado_en

    @property
    def periodo(self) -> Periodo:
        return self._periodo

    @property
    def lineas(self) -> tuple[LineaDePago, ...]:
        return self._lineas

    @property
    def incidencias(self) -> tuple[Incidencia, ...]:
        return self._incidencias

    @property
    def cerrado_en(self) -> datetime:
        return self._cerrado_en

    @property
    def total_a_pagar(self) -> Decimal:
        return sum((linea.monto for linea in self._lineas), Decimal(0))

    @property
    def horas_no_pagadas(self) -> Decimal:
        return sum((linea.horas_no_pagadas for linea in self._lineas), Decimal(0))

    @property
    def requiere_atencion(self) -> bool:
        return bool(self._incidencias) or self.horas_no_pagadas > 0

    def linea_de(self, asistente_id: str) -> LineaDePago:
        for linea in self._lineas:
            if linea.asistente_id == asistente_id:
                return linea
        raise RecursoNoEncontrado(f"no hay linea para {asistente_id}")

    def filas_para_becas(self) -> list[tuple[str, ...]]:
        """Contenido del archivo que acepta Becas (sin escribirlo)."""
        filas: list[tuple[str, ...]] = [ENCABEZADO_BECAS]
        for linea in sorted(self._lineas, key=lambda l: l.carne):
            filas.append(
                (
                    str(self._periodo),
                    linea.carne,
                    linea.nombre,
                    linea.categoria.value,
                    str(linea.horas_base),
                    str(linea.horas_recargo),
                    str(linea.horas_no_pagadas),
                    str(linea.monto),
                )
            )
        return filas


class CalculadoraDePago:
    """Servicio de dominio: de marcas reales a lineas de pago."""

    @staticmethod
    def calcular(
        periodo: Periodo,
        asistentes: Mapping[str, Asistente],
        turnos: Iterable[Turno],
        tarifario_para: Callable[[date], Tarifario],
    ) -> tuple[list[LineaDePago], list[Incidencia]]:
        incidencias: list[Incidencia] = []
        trabajados: dict[str, list[Turno]] = defaultdict(list)

        for turno in turnos:
            if turno.marca is None:
                continue  # no cubierto: no hay horas que pagar
            asistente_id = turno.asistente_id
            if asistente_id is None:
                continue
            if turno.tiene_marca_incompleta:
                if periodo.contiene(turno.franja.inicio.date()):
                    incidencias.append(
                        Incidencia(
                            asistente_id,
                            turno.id,
                            "entrada sin salida: no se paga, revisar por fuera",
                        )
                    )
                continue
            trabajados[asistente_id].append(turno)

        lineas: list[LineaDePago] = []
        for asistente_id in sorted(trabajados):
            asistente = asistentes.get(asistente_id)
            if asistente is None:
                raise RecursoNoEncontrado(f"asistente {asistente_id} desconocido")
            linea, no_pagadas = CalculadoraDePago._linea(
                periodo, asistente, trabajados[asistente_id], tarifario_para
            )
            if linea is not None:
                lineas.append(linea)
            if no_pagadas > 0:
                incidencias.append(
                    Incidencia(
                        asistente_id,
                        None,
                        f"{redondear(no_pagadas)} h sobre el tope semanal, registradas sin pagar",
                    )
                )
        return lineas, incidencias

    @staticmethod
    def _linea(
        periodo: Periodo,
        asistente: Asistente,
        turnos: list[Turno],
        tarifario_para: Callable[[date], Tarifario],
    ) -> tuple[LineaDePago | None, Decimal]:
        acumulado: dict[Semana, Decimal] = defaultdict(Decimal)
        base = recargo = no_pagadas = monto = Decimal(0)
        hubo_horas_en_el_mes = False
        tope = asistente.tope_horas_semanales

        # Orden cronologico: las horas que pasan el tope son las ultimas.
        for turno in sorted(turnos, key=lambda t: t.marca.entrada):  # type: ignore[union-attr]
            semana = turno.franja.semana
            horas = turno.horas_trabajadas
            disponibles = max(Decimal(0), tope - acumulado[semana])
            pagables = min(horas, disponibles)
            acumulado[semana] += horas

            fecha = turno.franja.inicio.date()
            if not periodo.contiene(fecha):
                continue  # cuenta para el tope de la semana, pero se paga en otro mes
            hubo_horas_en_el_mes = True
            no_pagadas += horas - pagables
            tarifario = tarifario_para(fecha)
            if turno.lleva_recargo:
                recargo += pagables
                monto += pagables * tarifario.tarifa_con_recargo(asistente.categoria)
            else:
                base += pagables
                monto += pagables * tarifario.tarifa_base(asistente.categoria)

        if not hubo_horas_en_el_mes:
            return None, Decimal(0)
        linea = LineaDePago(
            asistente.id,
            asistente.carne,
            asistente.nombre,
            asistente.categoria,
            base,
            recargo,
            no_pagadas,
            monto,
        )
        return linea, no_pagadas
