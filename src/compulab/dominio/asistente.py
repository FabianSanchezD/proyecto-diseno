"""Asistentes estudiantiles admitidos."""

from __future__ import annotations

from datetime import time
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Iterable

from compulab.dominio.errores import AsistenteInactivo, DatoInvalido, EstadoInvalido
from compulab.dominio.tiempo import Franja


class Categoria(Enum):
    """Las dos categorias de asistente; cada una tiene su tarifa por hora."""

    A = "A"
    B = "B"


class EstadoAsistente(Enum):
    ACTIVO = "activo"
    RENUNCIO = "renuncio"
    DADO_DE_BAJA = "dado_de_baja"


def _decimal_positivo(valor: object, que: str) -> Decimal:
    try:
        numero = Decimal(str(valor))
    except InvalidOperation as error:
        raise DatoInvalido(f"{que} debe ser un numero") from error
    if numero <= 0:
        raise DatoInvalido(f"{que} debe ser mayor que cero")
    return numero


class BloqueDisponible:
    """Bloque horario semanal que el estudiante declaro en su postulacion."""

    __slots__ = ("_dia_semana", "_desde", "_hasta")

    def __init__(self, dia_semana: int, desde: time, hasta: time) -> None:
        if not isinstance(dia_semana, int) or not 0 <= dia_semana <= 6:
            raise DatoInvalido("el dia de la semana va de 0 (lunes) a 6 (domingo)")
        if hasta <= desde:
            raise DatoInvalido("el bloque debe terminar despues de empezar")
        self._dia_semana = dia_semana
        self._desde = desde
        self._hasta = hasta

    @property
    def dia_semana(self) -> int:
        return self._dia_semana

    @property
    def desde(self) -> time:
        return self._desde

    @property
    def hasta(self) -> time:
        return self._hasta

    def cubre(self, franja: Franja) -> bool:
        return (
            franja.es_de_un_solo_dia()
            and franja.inicio.weekday() == self._dia_semana
            and self._desde <= franja.inicio.time()
            and franja.fin.time() <= self._hasta
        )


class Asistente:
    """Estudiante admitido como asistente para el semestre."""

    __slots__ = (
        "_id",
        "_nombre",
        "_carne",
        "_categoria",
        "_tope",
        "_disponibilidad",
        "_estado",
    )

    def __init__(
        self,
        id: str,
        nombre: str,
        carne: str,
        categoria: Categoria,
        tope_horas_semanales: Decimal | int | str,
        disponibilidad: Iterable[BloqueDisponible],
        estado: EstadoAsistente = EstadoAsistente.ACTIVO,
    ) -> None:
        if not id or not id.strip():
            raise DatoInvalido("el asistente necesita identificador")
        if not nombre or not nombre.strip():
            raise DatoInvalido("el asistente necesita nombre")
        if not carne or not carne.strip():
            raise DatoInvalido("el asistente necesita carne")
        if not isinstance(categoria, Categoria):
            raise DatoInvalido("categoria desconocida")
        if not isinstance(estado, EstadoAsistente):
            raise DatoInvalido("estado desconocido")
        bloques = tuple(disponibilidad)
        if not bloques:
            raise DatoInvalido("la postulacion debe declarar al menos un bloque")
        self._id = id
        self._nombre = nombre
        self._carne = carne
        self._categoria = categoria
        self._tope = _decimal_positivo(tope_horas_semanales, "el tope semanal")
        self._disponibilidad = bloques
        self._estado = estado

    @property
    def id(self) -> str:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def carne(self) -> str:
        return self._carne

    @property
    def categoria(self) -> Categoria:
        return self._categoria

    @property
    def tope_horas_semanales(self) -> Decimal:
        return self._tope

    @property
    def disponibilidad(self) -> tuple[BloqueDisponible, ...]:
        return self._disponibilidad

    @property
    def estado(self) -> EstadoAsistente:
        return self._estado

    @property
    def esta_activo(self) -> bool:
        return self._estado is EstadoAsistente.ACTIVO

    def asegurar_activo(self) -> None:
        if not self.esta_activo:
            raise AsistenteInactivo(f"{self._nombre} ya no esta activo")

    def disponible_en(self, franja: Franja) -> bool:
        return any(bloque.cubre(franja) for bloque in self._disponibilidad)

    def corregir_tope(self, nuevo_tope: Decimal | int | str) -> None:
        """Becas puede cambiar el tope; soporte lo corrige aqui."""
        self._tope = _decimal_positivo(nuevo_tope, "el tope semanal")

    def renunciar(self) -> None:
        self._terminar(EstadoAsistente.RENUNCIO)

    def dar_de_baja(self) -> None:
        self._terminar(EstadoAsistente.DADO_DE_BAJA)

    def _terminar(self, estado: EstadoAsistente) -> None:
        if not self.esta_activo:
            raise EstadoInvalido("el asistente ya no estaba activo")
        self._estado = estado
