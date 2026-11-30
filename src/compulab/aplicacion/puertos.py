"""Puertos: todo lo que los casos de uso necesitan del mundo exterior.

Se declaran como Protocol y se inyectan por constructor. La infraestructura
(PostgreSQL, correo, archivos, reloj) los implementa; las pruebas usan dobles.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Protocol

from compulab.dominio.asistente import Asistente
from compulab.dominio.cierre import CierreMensual
from compulab.dominio.laboratorio import Laboratorio, Maquina
from compulab.dominio.reserva import Reserva
from compulab.dominio.tarifas import Tarifario
from compulab.dominio.tiempo import Periodo
from compulab.dominio.turno import Turno
from compulab.dominio.usuarios import Usuario


class Reloj(Protocol):
    def ahora(self) -> datetime: ...


class Notificador(Protocol):
    def notificar(self, destinatario_id: str, asunto: str, mensaje: str) -> None: ...


class DirectorioInstitucional(Protocol):
    """Operado por el Centro de Computo: dice quien es quien."""

    def es_estudiante_de_la_escuela(self, usuario_id: str) -> bool: ...


class RepositorioUsuarios(Protocol):
    def obtener(self, usuario_id: str) -> Usuario: ...


class RepositorioAsistentes(Protocol):
    def obtener(self, asistente_id: str) -> Asistente: ...


class RepositorioLaboratorios(Protocol):
    def obtener(self, laboratorio_id: str) -> Laboratorio: ...

    def obtener_maquina(self, maquina_id: str) -> Maquina: ...


class RepositorioTurnos(Protocol):
    def siguiente_id(self) -> str: ...

    def guardar(self, turno: Turno) -> None: ...

    def de_asistente(
        self, asistente_id: str, desde: datetime, hasta: datetime
    ) -> list[Turno]: ...

    def de_laboratorio(
        self, laboratorio_id: str, desde: datetime, hasta: datetime
    ) -> list[Turno]: ...

    def entre(self, desde: datetime, hasta: datetime) -> list[Turno]: ...


class RepositorioReservas(Protocol):
    def siguiente_id(self) -> str: ...

    def guardar(self, reserva: Reserva) -> None: ...

    def de_maquina(
        self, maquina_id: str, desde: datetime, hasta: datetime
    ) -> list[Reserva]: ...

    def de_estudiante(self, estudiante_id: str) -> list[Reserva]: ...


class RepositorioCierres(Protocol):
    def existe(self, periodo: Periodo) -> bool: ...

    def guardar(self, cierre: CierreMensual) -> None: ...


class ProveedorDeTarifas(Protocol):
    """Lanza TarifarioNoDefinido si no hay tarifas para la fecha."""

    def vigente_en(self, fecha: date) -> Tarifario: ...


class ExportadorBecas(Protocol):
    """Genera el archivo que acepta Becas y devuelve su referencia."""

    def exportar(self, cierre: CierreMensual) -> str: ...
