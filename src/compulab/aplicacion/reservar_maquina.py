"""CU-02 Reservar una maquina."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from compulab.aplicacion.puertos import (
    DirectorioInstitucional,
    Notificador,
    RepositorioLaboratorios,
    RepositorioReservas,
    RepositorioTurnos,
    Reloj,
)
from compulab.dominio.errores import PermisoDenegado
from compulab.dominio.reserva import PoliticaDeReservas, Reserva
from compulab.dominio.tiempo import Franja

# Ventana para buscar los turnos que podrian cubrir la franja pedida.
_MARGEN_DE_TURNOS = timedelta(days=1)


@dataclass(frozen=True)
class SolicitudReserva:
    estudiante_id: str
    maquina_id: str
    inicio: datetime
    fin: datetime


class ReservarMaquina:
    def __init__(
        self,
        directorio: DirectorioInstitucional,
        laboratorios: RepositorioLaboratorios,
        turnos: RepositorioTurnos,
        reservas: RepositorioReservas,
        notificador: Notificador,
        reloj: Reloj,
    ) -> None:
        self._directorio = directorio
        self._laboratorios = laboratorios
        self._turnos = turnos
        self._reservas = reservas
        self._notificador = notificador
        self._reloj = reloj

    def ejecutar(self, solicitud: SolicitudReserva) -> Reserva:
        if not self._directorio.es_estudiante_de_la_escuela(solicitud.estudiante_id):
            raise PermisoDenegado("solo reservan estudiantes de la Escuela")

        franja = Franja(solicitud.inicio, solicitud.fin)
        maquina = self._laboratorios.obtener_maquina(solicitud.maquina_id)
        ahora = self._reloj.ahora()

        turnos_del_laboratorio = self._turnos.de_laboratorio(
            maquina.laboratorio_id,
            franja.inicio - _MARGEN_DE_TURNOS,
            franja.fin + _MARGEN_DE_TURNOS,
        )
        reservas_de_la_maquina = self._reservas.de_maquina(
            maquina.id, franja.inicio, franja.fin
        )
        reservas_del_estudiante = self._reservas.de_estudiante(solicitud.estudiante_id)

        PoliticaDeReservas.verificar(
            franja,
            maquina,
            ahora,
            turnos_del_laboratorio,
            reservas_de_la_maquina,
            reservas_del_estudiante,
        )

        reserva = Reserva(
            self._reservas.siguiente_id(),
            solicitud.estudiante_id,
            maquina.laboratorio_id,
            maquina.id,
            franja,
        )
        self._reservas.guardar(reserva)
        self._notificador.notificar(
            solicitud.estudiante_id,
            "Reserva confirmada",
            f"Maquina {maquina.id}, {franja.inicio:%d/%m %H:%M} a {franja.fin:%H:%M}. "
            f"Si no llega antes de las {reserva.plazo_de_presentacion:%H:%M} se libera.",
        )
        return reserva
