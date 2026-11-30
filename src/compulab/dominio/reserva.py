"""Reservas de maquinas y la politica que las gobierna."""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import Iterable

from compulab.dominio.errores import (
    CuotaSemanalExcedida,
    DatoInvalido,
    DuracionExcedida,
    EstadoInvalido,
    FranjaEnElPasado,
    LaboratorioCerrado,
    MaquinaFueraDeServicio,
    MaquinaOcupada,
    ReservaActivaExistente,
)
from compulab.dominio.laboratorio import Maquina
from compulab.dominio.tiempo import Franja
from compulab.dominio.turno import Turno

DURACION_MAXIMA = timedelta(hours=2)
HORAS_MAXIMAS_POR_SEMANA = Decimal(6)
TOLERANCIA_DE_LLEGADA = timedelta(minutes=15)


class EstadoReserva(Enum):
    ACTIVA = "activa"
    EN_USO = "en_uso"
    FINALIZADA = "finalizada"
    LIBERADA = "liberada"
    CANCELADA = "cancelada"


class Reserva:
    __slots__ = (
        "_id",
        "_estudiante_id",
        "_laboratorio_id",
        "_maquina_id",
        "_franja",
        "_estado",
        "_motivo_cancelacion",
    )

    def __init__(
        self,
        id: str,
        estudiante_id: str,
        laboratorio_id: str,
        maquina_id: str,
        franja: Franja,
        estado: EstadoReserva = EstadoReserva.ACTIVA,
    ) -> None:
        if not id or not id.strip():
            raise DatoInvalido("la reserva necesita identificador")
        if not estudiante_id or not estudiante_id.strip():
            raise DatoInvalido("la reserva es de un estudiante")
        if not laboratorio_id or not maquina_id:
            raise DatoInvalido("la reserva es sobre una maquina de un laboratorio")
        if not isinstance(franja, Franja):
            raise DatoInvalido("la reserva necesita una franja")
        if franja.duracion > DURACION_MAXIMA:
            raise DuracionExcedida("una reserva no puede pasar de dos horas")
        if not isinstance(estado, EstadoReserva):
            raise DatoInvalido("estado de reserva desconocido")
        self._id = id
        self._estudiante_id = estudiante_id
        self._laboratorio_id = laboratorio_id
        self._maquina_id = maquina_id
        self._franja = franja
        self._estado = estado
        self._motivo_cancelacion: str | None = None

    @property
    def id(self) -> str:
        return self._id

    @property
    def estudiante_id(self) -> str:
        return self._estudiante_id

    @property
    def laboratorio_id(self) -> str:
        return self._laboratorio_id

    @property
    def maquina_id(self) -> str:
        return self._maquina_id

    @property
    def franja(self) -> Franja:
        return self._franja

    @property
    def estado(self) -> EstadoReserva:
        return self._estado

    @property
    def motivo_cancelacion(self) -> str | None:
        return self._motivo_cancelacion

    @property
    def plazo_de_presentacion(self) -> datetime:
        return self._franja.inicio + TOLERANCIA_DE_LLEGADA

    @property
    def ocupa_la_maquina(self) -> bool:
        return self._estado in (EstadoReserva.ACTIVA, EstadoReserva.EN_USO)

    @property
    def cuenta_para_la_cuota(self) -> bool:
        return self._estado is not EstadoReserva.CANCELADA

    def esta_activa(self, ahora: datetime) -> bool:
        return self.ocupa_la_maquina and self._franja.fin > ahora

    def registrar_llegada(self, momento: datetime) -> None:
        if self._estado is not EstadoReserva.ACTIVA:
            raise EstadoInvalido("la reserva no esta activa")
        if momento > self.plazo_de_presentacion:
            raise EstadoInvalido("paso la tolerancia de quince minutos")
        self._estado = EstadoReserva.EN_USO

    def liberar_si_no_se_presento(self, ahora: datetime) -> bool:
        """Pasados quince minutos sin llegada, la maquina vuelve a quedar libre."""
        if self._estado is EstadoReserva.ACTIVA and ahora > self.plazo_de_presentacion:
            self._estado = EstadoReserva.LIBERADA
            return True
        return False

    def finalizar(self) -> None:
        if self._estado is not EstadoReserva.EN_USO:
            raise EstadoInvalido("solo se finaliza una reserva en uso")
        self._estado = EstadoReserva.FINALIZADA

    def cancelar(self, motivo: str) -> None:
        """Por maquina fuera de servicio o porque el turno se cayo."""
        if not self.ocupa_la_maquina:
            raise EstadoInvalido("la reserva ya no estaba vigente")
        if not motivo or not motivo.strip():
            raise DatoInvalido("una cancelacion dice por que")
        self._estado = EstadoReserva.CANCELADA
        self._motivo_cancelacion = motivo


class PoliticaDeReservas:
    """Reglas que la Coordinacion de Soporte quiere que se respeten."""

    @staticmethod
    def laboratorio_abierto_durante(franja: Franja, turnos: Iterable[Turno]) -> bool:
        """Hay turnos vigentes que cubren la franja completa, sin huecos."""
        cursor = franja.inicio
        for turno in sorted(
            (t for t in turnos if t.esta_vigente), key=lambda t: t.franja.inicio
        ):
            if turno.franja.inicio <= cursor < turno.franja.fin:
                cursor = turno.franja.fin
            if cursor >= franja.fin:
                return True
        return cursor >= franja.fin

    @staticmethod
    def horas_reservadas_en_la_semana(
        franja: Franja, reservas_del_estudiante: Iterable[Reserva]
    ) -> Decimal:
        semana = franja.semana
        return sum(
            (
                r.franja.horas
                for r in reservas_del_estudiante
                if r.cuenta_para_la_cuota and semana.contiene(r.franja.inicio.date())
            ),
            Decimal(0),
        )

    @classmethod
    def verificar(
        cls,
        franja: Franja,
        maquina: Maquina,
        ahora: datetime,
        turnos_del_laboratorio: Iterable[Turno],
        reservas_de_la_maquina: Iterable[Reserva],
        reservas_del_estudiante: Iterable[Reserva],
    ) -> None:
        reservas_estudiante = tuple(reservas_del_estudiante)
        if franja.duracion > DURACION_MAXIMA:
            raise DuracionExcedida("una reserva no puede pasar de dos horas")
        if franja.inicio < ahora:
            raise FranjaEnElPasado("no se reserva una franja que ya empezo")
        if not cls.laboratorio_abierto_durante(franja, turnos_del_laboratorio):
            raise LaboratorioCerrado("no hay turno de asistente que cubra esa franja")
        if not maquina.en_servicio:
            raise MaquinaFueraDeServicio(f"la maquina {maquina.id} esta fuera de servicio")
        for reserva in reservas_de_la_maquina:
            if reserva.ocupa_la_maquina and reserva.franja.se_traslapa_con(franja):
                raise MaquinaOcupada(f"la maquina {maquina.id} ya esta reservada")
        if any(r.esta_activa(ahora) for r in reservas_estudiante):
            raise ReservaActivaExistente("ya tiene una reserva activa")
        acumuladas = cls.horas_reservadas_en_la_semana(franja, reservas_estudiante)
        if acumuladas + franja.horas > HORAS_MAXIMAS_POR_SEMANA:
            raise CuotaSemanalExcedida(
                f"lleva {acumuladas} h esta semana y el maximo es {HORAS_MAXIMAS_POR_SEMANA} h"
            )
