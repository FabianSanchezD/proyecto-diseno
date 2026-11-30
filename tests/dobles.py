"""Dobles de prueba: implementan los puertos en memoria.

Ninguna prueba toca base de datos, red, archivos ni el reloj real.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from decimal import Decimal

from compulab.dominio.asistente import Asistente, BloqueDisponible, Categoria
from compulab.dominio.cierre import CierreMensual
from compulab.dominio.errores import RecursoNoEncontrado
from compulab.dominio.laboratorio import Laboratorio, Maquina
from compulab.dominio.reserva import Reserva
from compulab.dominio.tarifas import CatalogoDeTarifas, Tarifario
from compulab.dominio.tiempo import Periodo
from compulab.dominio.turno import Turno
from compulab.dominio.usuarios import Usuario

# Semana de referencia para las pruebas: lunes 7 de diciembre de 2026.
LUNES = date(2026, 12, 7)


def en(dia: int, hora: int, minuto: int = 0, lunes: date = LUNES) -> datetime:
    """Fecha y hora dentro de la semana de referencia (0 = lunes)."""
    return datetime.combine(lunes + timedelta(days=dia), time(hora, minuto))


def disponibilidad_completa() -> list[BloqueDisponible]:
    return [BloqueDisponible(d, time(7, 0), time(22, 0)) for d in range(7)]


def nuevo_asistente(
    id: str = "ana",
    tope: Decimal | int | str = 20,
    categoria: Categoria = Categoria.A,
    disponibilidad: list[BloqueDisponible] | None = None,
) -> Asistente:
    return Asistente(
        id,
        id.capitalize(),
        f"2024{sum(map(ord, id)):05d}",
        categoria,
        tope,
        disponibilidad if disponibilidad is not None else disponibilidad_completa(),
    )


class RelojFijo:
    def __init__(self, momento: datetime) -> None:
        self._momento = momento

    def ahora(self) -> datetime:
        return self._momento

    def avanzar(self, delta: timedelta) -> None:
        self._momento += delta


class NotificadorEspia:
    def __init__(self) -> None:
        self.enviados: list[tuple[str, str, str]] = []

    def notificar(self, destinatario_id: str, asunto: str, mensaje: str) -> None:
        self.enviados.append((destinatario_id, asunto, mensaje))

    def para(self, destinatario_id: str) -> list[tuple[str, str, str]]:
        return [e for e in self.enviados if e[0] == destinatario_id]


class DirectorioFalso:
    def __init__(self, estudiantes: set[str]) -> None:
        self._estudiantes = estudiantes

    def es_estudiante_de_la_escuela(self, usuario_id: str) -> bool:
        return usuario_id in self._estudiantes


class _Diccionario:
    def __init__(self, elementos: list) -> None:  # type: ignore[type-arg]
        self._elementos = {e.id: e for e in elementos}

    def obtener(self, id: str):  # type: ignore[no-untyped-def]
        try:
            return self._elementos[id]
        except KeyError as error:
            raise RecursoNoEncontrado(id) from error


class RepositorioUsuariosFalso(_Diccionario):
    def __init__(self, usuarios: list[Usuario]) -> None:
        super().__init__(usuarios)


class RepositorioAsistentesFalso(_Diccionario):
    def __init__(self, asistentes: list[Asistente]) -> None:
        super().__init__(asistentes)


class RepositorioLaboratoriosFalso(_Diccionario):
    def __init__(self, laboratorios: list[Laboratorio], maquinas: list[Maquina]) -> None:
        super().__init__(laboratorios)
        self._maquinas = {m.id: m for m in maquinas}

    def obtener_maquina(self, maquina_id: str) -> Maquina:
        try:
            return self._maquinas[maquina_id]
        except KeyError as error:
            raise RecursoNoEncontrado(maquina_id) from error


class RepositorioTurnosFalso:
    def __init__(self, turnos: list[Turno] | None = None) -> None:
        self._turnos: dict[str, Turno] = {t.id: t for t in turnos or []}
        self._contador = 0
        self.guardados: list[Turno] = []

    def siguiente_id(self) -> str:
        self._contador += 1
        return f"T-nuevo-{self._contador}"

    def guardar(self, turno: Turno) -> None:
        self._turnos[turno.id] = turno
        self.guardados.append(turno)

    def todos(self) -> list[Turno]:
        return list(self._turnos.values())

    def de_asistente(self, asistente_id: str, desde: datetime, hasta: datetime) -> list[Turno]:
        return [
            t
            for t in self._turnos.values()
            if t.asistente_id == asistente_id and desde <= t.franja.inicio < hasta
        ]

    def de_laboratorio(
        self, laboratorio_id: str, desde: datetime, hasta: datetime
    ) -> list[Turno]:
        return [
            t
            for t in self._turnos.values()
            if t.laboratorio_id == laboratorio_id and desde <= t.franja.inicio < hasta
        ]

    def entre(self, desde: datetime, hasta: datetime) -> list[Turno]:
        return [t for t in self._turnos.values() if desde <= t.franja.inicio < hasta]


class RepositorioReservasFalso:
    def __init__(self, reservas: list[Reserva] | None = None) -> None:
        self._reservas: dict[str, Reserva] = {r.id: r for r in reservas or []}
        self._contador = 0
        self.guardadas: list[Reserva] = []

    def siguiente_id(self) -> str:
        self._contador += 1
        return f"R-nueva-{self._contador}"

    def guardar(self, reserva: Reserva) -> None:
        self._reservas[reserva.id] = reserva
        self.guardadas.append(reserva)

    def de_maquina(self, maquina_id: str, desde: datetime, hasta: datetime) -> list[Reserva]:
        return [
            r
            for r in self._reservas.values()
            if r.maquina_id == maquina_id and r.franja.inicio < hasta and desde < r.franja.fin
        ]

    def de_estudiante(self, estudiante_id: str) -> list[Reserva]:
        return [r for r in self._reservas.values() if r.estudiante_id == estudiante_id]


class RepositorioCierresFalso:
    def __init__(self) -> None:
        self.cierres: dict[Periodo, CierreMensual] = {}

    def existe(self, periodo: Periodo) -> bool:
        return periodo in self.cierres

    def guardar(self, cierre: CierreMensual) -> None:
        self.cierres[cierre.periodo] = cierre


class ProveedorDeTarifasFalso:
    def __init__(self, tarifarios: list[Tarifario]) -> None:
        self._catalogo = CatalogoDeTarifas(tarifarios)

    def vigente_en(self, fecha: date) -> Tarifario:
        return self._catalogo.vigente_en(fecha)


class ExportadorEspia:
    def __init__(self) -> None:
        self.exportados: list[CierreMensual] = []

    def exportar(self, cierre: CierreMensual) -> str:
        self.exportados.append(cierre)
        return f"becas-{cierre.periodo}.csv"
