"""CU-01 Asignar turno: una prueba por poscondicion y por extension."""

from __future__ import annotations

from datetime import datetime, time
from decimal import Decimal

import pytest

from compulab.aplicacion.asignar_turno import AsignarTurno, SolicitudAsignarTurno
from compulab.dominio.asistente import BloqueDisponible
from compulab.dominio.errores import (
    AsistenteInactivo,
    FranjaEnElPasado,
    FranjaInvalida,
    FueraDeDisponibilidad,
    PermisoDenegado,
    TopeSemanalExcedido,
    TraslapeDeTurno,
)
from compulab.dominio.horario import ReglasDeAsignacion
from compulab.dominio.laboratorio import Laboratorio
from compulab.dominio.tiempo import Franja, Semana
from compulab.dominio.turno import EstadoTurno, Turno
from compulab.dominio.usuarios import Rol, Usuario
from tests.dobles import (
    LUNES,
    NotificadorEspia,
    RelojFijo,
    RepositorioAsistentesFalso,
    RepositorioLaboratoriosFalso,
    RepositorioTurnosFalso,
    RepositorioUsuariosFalso,
    en,
    nuevo_asistente,
)


class Escenario:
    def __init__(self) -> None:
        self.ana = nuevo_asistente(
            "ana",
            tope=10,
            disponibilidad=[BloqueDisponible(d, time(8), time(17)) for d in range(5)],
        )
        self.beto = nuevo_asistente("beto")
        self.beto.dar_de_baja()
        self.turnos = RepositorioTurnosFalso()
        self.notificador = NotificadorEspia()
        self.caso = AsignarTurno(
            RepositorioUsuariosFalso(
                [
                    Usuario("sop", "Soporte", Rol.COORDINADOR_SOPORTE),
                    Usuario("coord1", "Coord L1", Rol.COORDINADOR_LABORATORIO, "L1"),
                    Usuario("coord2", "Coord L2", Rol.COORDINADOR_LABORATORIO, "L2"),
                ]
            ),
            RepositorioLaboratoriosFalso(
                [
                    Laboratorio("L1", "Lab 1", "Cartago", ["M1"]),
                    Laboratorio("L2", "Lab 2", "San Jose", ["M2"]),
                ],
                [],
            ),
            RepositorioAsistentesFalso([self.ana, self.beto]),
            self.turnos,
            self.notificador,
            RelojFijo(datetime(2026, 11, 30, 8, 0)),
        )

    def asignar(
        self,
        inicio: datetime,
        fin: datetime,
        asistente: str = "ana",
        laboratorio: str = "L1",
        solicitante: str = "coord1",
        acepta: bool = False,
    ) -> Turno:
        return self.caso.ejecutar(
            SolicitudAsignarTurno(solicitante, laboratorio, asistente, inicio, fin, acepta)
        )


@pytest.fixture
def esc() -> Escenario:
    return Escenario()


# Poscondiciones


def test_p1_crea_un_turno_con_laboratorio_franja_y_asistente(esc: Escenario) -> None:
    turno = esc.asignar(en(0, 8), en(0, 12))

    assert esc.turnos.guardados == [turno]
    assert turno.laboratorio_id == "L1"
    assert turno.franja == Franja(en(0, 8), en(0, 12))
    assert turno.asistente_id == "ana"


def test_p2_el_turno_queda_asignado(esc: Escenario) -> None:
    turno = esc.asignar(en(0, 8), en(0, 12))

    assert turno.estado is EstadoTurno.ASIGNADO


def test_p3_las_horas_de_la_semana_suben_sin_pasar_el_tope(esc: Escenario) -> None:
    semana = Semana(LUNES)
    esc.asignar(en(0, 8), en(0, 12))
    esc.asignar(en(1, 8), en(1, 14))

    horas = ReglasDeAsignacion.horas_en_semana(esc.turnos.todos(), semana)
    assert horas == Decimal(10)
    assert horas <= esc.ana.tope_horas_semanales


def test_p4_un_turno_dentro_de_la_disponibilidad_no_queda_marcado(esc: Escenario) -> None:
    turno = esc.asignar(en(0, 8), en(0, 12))

    assert turno.fuera_de_disponibilidad_aceptado is False


def test_p5_se_notifica_al_asistente(esc: Escenario) -> None:
    esc.asignar(en(0, 8), en(0, 12))

    assert len(esc.notificador.para("ana")) == 1


# Extensiones


def test_e1_un_coordinador_no_toca_el_horario_de_otro_laboratorio(esc: Escenario) -> None:
    with pytest.raises(PermisoDenegado):
        esc.asignar(en(0, 8), en(0, 12), laboratorio="L2", solicitante="coord1")
    assert esc.turnos.guardados == []


def test_e1_el_coordinador_de_soporte_asigna_en_cualquier_laboratorio(esc: Escenario) -> None:
    turno = esc.asignar(en(0, 8), en(0, 12), laboratorio="L2", solicitante="sop")

    assert turno.laboratorio_id == "L2"


@pytest.mark.parametrize(
    ("inicio", "fin"),
    [(en(0, 12), en(0, 8)), (en(0, 20), en(1, 2))],
    ids=["fin-antes-del-inicio", "cruza-la-medianoche"],
)
def test_e2_franja_invalida(esc: Escenario, inicio: datetime, fin: datetime) -> None:
    with pytest.raises(FranjaInvalida):
        esc.asignar(inicio, fin)


def test_e3_no_se_asigna_en_el_pasado(esc: Escenario) -> None:
    with pytest.raises(FranjaEnElPasado):
        esc.asignar(datetime(2026, 11, 30, 7, 0), datetime(2026, 11, 30, 10, 0))


def test_e4_asistente_inactivo(esc: Escenario) -> None:
    with pytest.raises(AsistenteInactivo):
        esc.asignar(en(0, 8), en(0, 12), asistente="beto")


def test_e5_traslape_en_el_mismo_laboratorio(esc: Escenario) -> None:
    esc.asignar(en(0, 8), en(0, 12))

    with pytest.raises(TraslapeDeTurno):
        esc.asignar(en(0, 11), en(0, 13))


def test_e5_traslape_en_otro_laboratorio_y_otro_campus(esc: Escenario) -> None:
    esc.asignar(en(0, 8), en(0, 12), laboratorio="L1", solicitante="coord1")

    with pytest.raises(TraslapeDeTurno):
        esc.asignar(en(0, 10), en(0, 14), laboratorio="L2", solicitante="coord2")


def test_e5_turnos_consecutivos_no_se_traslapan(esc: Escenario) -> None:
    esc.asignar(en(0, 8), en(0, 12))
    turno = esc.asignar(en(0, 12), en(0, 14))

    assert turno.estado is EstadoTurno.ASIGNADO


def test_e6_tope_semanal_excedido(esc: Escenario) -> None:
    esc.asignar(en(0, 8), en(0, 16))  # 8 h de 10

    with pytest.raises(TopeSemanalExcedido):
        esc.asignar(en(1, 8), en(1, 11))  # llegaria a 11 h
    assert len(esc.turnos.guardados) == 1


def test_e6_llegar_exactamente_al_tope_se_permite(esc: Escenario) -> None:
    esc.asignar(en(0, 8), en(0, 16))
    turno = esc.asignar(en(1, 8), en(1, 10))

    assert turno.horas_programadas == Decimal(2)


def test_e7_fuera_de_disponibilidad_sin_aceptacion(esc: Escenario) -> None:
    with pytest.raises(FueraDeDisponibilidad):
        esc.asignar(en(5, 9), en(5, 12))  # sabado, no declarado
    assert esc.notificador.enviados == []


def test_e8_y_p4_fuera_de_disponibilidad_con_aceptacion_queda_registrado(
    esc: Escenario,
) -> None:
    turno = esc.asignar(en(5, 9), en(5, 12), acepta=True)

    assert turno.estado is EstadoTurno.ASIGNADO
    assert turno.fuera_de_disponibilidad_aceptado is True
