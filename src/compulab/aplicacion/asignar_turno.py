"""CU-01 Asignar un turno a un asistente."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from compulab.aplicacion.puertos import (
    Notificador,
    RepositorioAsistentes,
    RepositorioLaboratorios,
    RepositorioTurnos,
    RepositorioUsuarios,
    Reloj,
)
from compulab.dominio.errores import FranjaEnElPasado, FranjaInvalida, PermisoDenegado
from compulab.dominio.horario import ReglasDeAsignacion
from compulab.dominio.tiempo import Franja
from compulab.dominio.turno import Turno


@dataclass(frozen=True)
class SolicitudAsignarTurno:
    solicitante_id: str
    laboratorio_id: str
    asistente_id: str
    inicio: datetime
    fin: datetime
    asistente_acepta_fuera_de_disponibilidad: bool = False


class AsignarTurno:
    def __init__(
        self,
        usuarios: RepositorioUsuarios,
        laboratorios: RepositorioLaboratorios,
        asistentes: RepositorioAsistentes,
        turnos: RepositorioTurnos,
        notificador: Notificador,
        reloj: Reloj,
    ) -> None:
        self._usuarios = usuarios
        self._laboratorios = laboratorios
        self._asistentes = asistentes
        self._turnos = turnos
        self._notificador = notificador
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudAsignarTurno) -> Turno:
        solicitante = self._usuarios.obtener(solicitud.solicitante_id)
        if not solicitante.puede_gestionar_horario(solicitud.laboratorio_id):
            raise PermisoDenegado("solo arma el horario de su laboratorio")
        laboratorio = self._laboratorios.obtener(solicitud.laboratorio_id)

        franja = Franja(solicitud.inicio, solicitud.fin)
        if not franja.es_de_un_solo_dia():
            raise FranjaInvalida("un turno ocurre dentro de un solo dia")
        if franja.inicio <= self._reloj.ahora():
            raise FranjaEnElPasado("no se asignan turnos que ya empezaron")

        asistente = self._asistentes.obtener(solicitud.asistente_id)
        semana = franja.semana
        turnos_de_la_semana = self._turnos.de_asistente(
            asistente.id, semana.inicio, semana.fin
        )
        fuera_de_disponibilidad = ReglasDeAsignacion.verificar_asignacion(
            asistente,
            franja,
            turnos_de_la_semana,
            solicitud.asistente_acepta_fuera_de_disponibilidad,
        )

        turno = Turno(
            self._turnos.siguiente_id(),
            laboratorio.id,
            franja,
            asistente.id,
            fuera_de_disponibilidad_aceptado=fuera_de_disponibilidad,
        )
        self._turnos.guardar(turno)
        self._notificador.notificar(
            asistente.id,
            "Nuevo turno asignado",
            f"{laboratorio.nombre}: {franja.inicio:%d/%m %H:%M} a {franja.fin:%H:%M}",
        )
        return turno
