"""Ofertas de cambio de turno entre asistentes del mismo laboratorio."""

from __future__ import annotations

from datetime import datetime, timedelta
from enum import Enum
from typing import Iterable

from compulab.dominio.asistente import Asistente
from compulab.dominio.errores import DatoInvalido, OfertaNoDisponible
from compulab.dominio.horario import ReglasDeAsignacion
from compulab.dominio.turno import Turno

ANTICIPACION_DE_VENCIMIENTO = timedelta(hours=24)


class EstadoOferta(Enum):
    ABIERTA = "abierta"
    TOMADA = "tomada"
    APROBADA = "aprobada"
    RECHAZADA = "rechazada"
    RETIRADA = "retirada"
    VENCIDA = "vencida"


class OfertaDeTurno:
    __slots__ = ("_id", "_turno", "_ofertante_id", "_tomador_id", "_estado")

    def __init__(self, id: str, turno: Turno, ofrecida_en: datetime) -> None:
        if not id or not id.strip():
            raise DatoInvalido("la oferta necesita identificador")
        if turno.asistente_id is None:
            raise DatoInvalido("solo se ofrece un turno con responsable")
        if ofrecida_en >= turno.franja.inicio - ANTICIPACION_DE_VENCIMIENTO:
            raise OfertaNoDisponible("ya no se puede ofrecer: faltan menos de 24 h")
        turno.ofrecer()
        self._id = id
        self._turno = turno
        self._ofertante_id = turno.asistente_id
        self._tomador_id: str | None = None
        self._estado = EstadoOferta.ABIERTA

    @property
    def id(self) -> str:
        return self._id

    @property
    def turno(self) -> Turno:
        return self._turno

    @property
    def ofertante_id(self) -> str:
        return self._ofertante_id

    @property
    def tomador_id(self) -> str | None:
        return self._tomador_id

    @property
    def estado(self) -> EstadoOferta:
        return self._estado

    @property
    def vence_en(self) -> datetime:
        return self._turno.franja.inicio - ANTICIPACION_DE_VENCIMIENTO

    def tomar(self, asistente_id: str, momento: datetime) -> None:
        """El primero que la toma se queda con ella."""
        self._exigir(EstadoOferta.ABIERTA)
        if momento >= self.vence_en:
            raise OfertaNoDisponible("la oferta ya vencio")
        if asistente_id == self._ofertante_id:
            raise DatoInvalido("no se puede tomar la oferta propia")
        self._tomador_id = asistente_id
        self._estado = EstadoOferta.TOMADA

    def retirar(self) -> None:
        """Quien ofrecio puede retirar mientras nadie la haya tomado."""
        self._exigir(EstadoOferta.ABIERTA)
        self._turno.retirar_oferta()
        self._estado = EstadoOferta.RETIRADA

    def vencer_si_corresponde(self, ahora: datetime) -> bool:
        if self._estado is EstadoOferta.ABIERTA and ahora >= self.vence_en:
            self._turno.retirar_oferta()
            self._estado = EstadoOferta.VENCIDA
            return True
        return False

    def aprobar(self, tomador: Asistente, turnos_del_tomador: Iterable[Turno]) -> None:
        self._exigir(EstadoOferta.TOMADA)
        if tomador.id != self._tomador_id:
            raise DatoInvalido("se aprueba al asistente que tomo la oferta")
        ReglasDeAsignacion.verificar_cambio(
            tomador, self._turno.franja, turnos_del_tomador, self._turno.id
        )
        self._turno.transferir_a(tomador.id)
        self._estado = EstadoOferta.APROBADA

    def rechazar(self) -> None:
        """El coordinador puede rechazar sin dar razon; el turno vuelve."""
        self._exigir(EstadoOferta.TOMADA)
        self._turno.retirar_oferta()
        self._estado = EstadoOferta.RECHAZADA

    def _exigir(self, estado: EstadoOferta) -> None:
        if self._estado is not estado:
            raise OfertaNoDisponible(f"la oferta esta {self._estado.value}")
