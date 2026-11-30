"""Reglas que el horario no puede dejar pasar.

Se aplican al armar el horario y otra vez al aprobar un cambio de turno.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Iterable

from compulab.dominio.asistente import Asistente
from compulab.dominio.errores import (
    FueraDeDisponibilidad,
    TopeSemanalExcedido,
    TraslapeDeTurno,
)
from compulab.dominio.tiempo import Franja, Semana
from compulab.dominio.turno import Turno


class ReglasDeAsignacion:
    """Servicio de dominio sin estado que concentra las tres reglas."""

    @staticmethod
    def horas_en_semana(
        turnos: Iterable[Turno], semana: Semana, excluir_turno_id: str | None = None
    ) -> Decimal:
        return sum(
            (
                t.horas_programadas
                for t in turnos
                if t.esta_vigente
                and t.id != excluir_turno_id
                and semana.contiene(t.franja.inicio.date())
            ),
            Decimal(0),
        )

    @staticmethod
    def verificar_traslape(
        franja: Franja, turnos: Iterable[Turno], excluir_turno_id: str | None = None
    ) -> None:
        """Regla 1: nada de traslapes, aunque sean otros laboratorios o campus."""
        for turno in turnos:
            if (
                turno.esta_vigente
                and turno.id != excluir_turno_id
                and turno.franja.se_traslapa_con(franja)
            ):
                raise TraslapeDeTurno(
                    f"choca con el turno {turno.id} del laboratorio {turno.laboratorio_id}"
                )

    @classmethod
    def verificar_tope(
        cls,
        asistente: Asistente,
        franja: Franja,
        turnos: Iterable[Turno],
        excluir_turno_id: str | None = None,
    ) -> None:
        """Regla 2: nadie supera en ninguna semana el tope que fijo Becas."""
        ya_asignadas = cls.horas_en_semana(turnos, franja.semana, excluir_turno_id)
        total = ya_asignadas + franja.horas
        if total > asistente.tope_horas_semanales:
            raise TopeSemanalExcedido(
                f"{asistente.nombre} quedaria con {total} h y su tope es "
                f"{asistente.tope_horas_semanales} h"
            )

    @staticmethod
    def verificar_disponibilidad(
        asistente: Asistente, franja: Franja, asistente_acepta: bool
    ) -> bool:
        """Regla 3: solo bloques declarados, salvo que el asistente acepte.

        Devuelve True si la asignacion queda fuera de disponibilidad (aceptada).
        """
        if asistente.disponible_en(franja):
            return False
        if not asistente_acepta:
            raise FueraDeDisponibilidad(
                f"{asistente.nombre} no declaro ese bloque como disponible"
            )
        return True

    @classmethod
    def verificar_asignacion(
        cls,
        asistente: Asistente,
        franja: Franja,
        turnos_del_asistente: Iterable[Turno],
        asistente_acepta_fuera_de_disponibilidad: bool = False,
    ) -> bool:
        turnos = tuple(turnos_del_asistente)
        asistente.asegurar_activo()
        cls.verificar_traslape(franja, turnos)
        cls.verificar_tope(asistente, franja, turnos)
        return cls.verificar_disponibilidad(
            asistente, franja, asistente_acepta_fuera_de_disponibilidad
        )

    @classmethod
    def verificar_cambio(
        cls,
        asistente: Asistente,
        franja: Franja,
        turnos_del_asistente: Iterable[Turno],
        turno_id: str,
    ) -> None:
        """Al aprobar un cambio se revisan otra vez traslape y tope."""
        turnos = tuple(turnos_del_asistente)
        asistente.asegurar_activo()
        cls.verificar_traslape(franja, turnos, excluir_turno_id=turno_id)
        cls.verificar_tope(asistente, franja, turnos, excluir_turno_id=turno_id)
