"""CU-02 Reservar maquina: una prueba por poscondicion y por extension."""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from compulab.aplicacion.reservar_maquina import ReservarMaquina, SolicitudReserva
from compulab.dominio.errores import (
    CuotaSemanalExcedida,
    DuracionExcedida,
    FranjaEnElPasado,
    LaboratorioCerrado,
    MaquinaFueraDeServicio,
    MaquinaOcupada,
    PermisoDenegado,
    ReservaActivaExistente,
)
from compulab.dominio.laboratorio import EstadoMaquina, Laboratorio, Maquina
from compulab.dominio.reserva import EstadoReserva, PoliticaDeReservas, Reserva
from compulab.dominio.tiempo import Franja
from compulab.dominio.turno import EstadoTurno, Turno
from tests.dobles import (
    DirectorioFalso,
    NotificadorEspia,
    RelojFijo,
    RepositorioLaboratoriosFalso,
    RepositorioReservasFalso,
    RepositorioTurnosFalso,
    en,
)

# El reloj marca el miercoles de la semana de referencia a las 7:00.
AHORA = en(2, 7)


class Escenario:
    def __init__(self, reservas_previas: list[Reserva] | None = None) -> None:
        self.reloj = RelojFijo(AHORA)
        self.reservas = RepositorioReservasFalso(reservas_previas)
        self.notificador = NotificadorEspia()
        turnos = RepositorioTurnosFalso(
            [
                Turno("T1", "L1", Franja(en(2, 8), en(2, 12)), "ana"),
                Turno("T2", "L1", Franja(en(2, 12), en(2, 16)), "carla"),
                Turno("T3", "L1", Franja(en(3, 8), en(3, 12)), "ana"),
                Turno(
                    "T4",
                    "L1",
                    Franja(en(3, 14), en(3, 18)),
                    "beto",
                    estado=EstadoTurno.NO_CUBIERTO,
                ),
            ]
        )
        laboratorios = RepositorioLaboratoriosFalso(
            [Laboratorio("L1", "Lab 1", "Cartago", ["M1", "M2", "M3"])],
            [
                Maquina("M1", "L1"),
                Maquina("M2", "L1"),
                Maquina("M3", "L1", EstadoMaquina.FUERA_DE_SERVICIO),
            ],
        )
        self.caso = ReservarMaquina(
            DirectorioFalso({"est1", "est2"}),
            laboratorios,
            turnos,
            self.reservas,
            self.notificador,
            self.reloj,
        )

    def reservar(
        self, inicio: datetime, fin: datetime, maquina: str = "M1", estudiante: str = "est1"
    ) -> Reserva:
        return self.caso.ejecutar(SolicitudReserva(estudiante, maquina, inicio, fin))


@pytest.fixture
def esc() -> Escenario:
    return Escenario()


# Poscondiciones


def test_p1_crea_una_reserva_activa(esc: Escenario) -> None:
    reserva = esc.reservar(en(2, 9), en(2, 11))

    assert esc.reservas.guardadas == [reserva]
    assert reserva.estado is EstadoReserva.ACTIVA
    assert (reserva.estudiante_id, reserva.maquina_id) == ("est1", "M1")
    assert reserva.franja == Franja(en(2, 9), en(2, 11))


def test_p2_la_maquina_queda_ocupada_en_esa_franja(esc: Escenario) -> None:
    esc.reservar(en(2, 9), en(2, 11))

    with pytest.raises(MaquinaOcupada):
        esc.reservar(en(2, 10), en(2, 11), estudiante="est2")


def test_p3_si_no_llega_en_quince_minutos_la_maquina_se_libera(esc: Escenario) -> None:
    reserva = esc.reservar(en(2, 9), en(2, 11))
    assert reserva.plazo_de_presentacion == en(2, 9, 15)

    esc.reloj.avanzar(en(2, 9, 16) - AHORA)
    assert reserva.liberar_si_no_se_presento(esc.reloj.ahora()) is True
    assert reserva.estado is EstadoReserva.LIBERADA

    otra = esc.reservar(en(2, 9, 30), en(2, 11), estudiante="est2")
    assert otra.estado is EstadoReserva.ACTIVA


def test_p4_las_horas_reservadas_de_la_semana_suben(esc: Escenario) -> None:
    reserva = esc.reservar(en(2, 9), en(2, 10, 30))

    horas = PoliticaDeReservas.horas_reservadas_en_la_semana(
        reserva.franja, esc.reservas.de_estudiante("est1")
    )
    assert horas == Decimal("1.5")


def test_p5_se_notifica_la_confirmacion_al_estudiante(esc: Escenario) -> None:
    esc.reservar(en(2, 9), en(2, 11))

    (mensaje,) = esc.notificador.para("est1")
    assert "09:15" in mensaje[2]


# Extensiones


def test_e1_quien_no_es_estudiante_de_la_escuela_no_reserva(esc: Escenario) -> None:
    with pytest.raises(PermisoDenegado):
        esc.reservar(en(2, 9), en(2, 11), estudiante="intruso")


def test_e2_una_reserva_no_pasa_de_dos_horas(esc: Escenario) -> None:
    with pytest.raises(DuracionExcedida):
        esc.reservar(en(2, 8), en(2, 10, 1))


def test_e3_no_se_reserva_en_el_pasado(esc: Escenario) -> None:
    with pytest.raises(FranjaEnElPasado):
        esc.reservar(en(2, 6), en(2, 7, 30))


def test_e4_laboratorio_cerrado_sin_turno(esc: Escenario) -> None:
    with pytest.raises(LaboratorioCerrado):
        esc.reservar(en(2, 16), en(2, 17))


def test_e4_laboratorio_cerrado_si_el_turno_no_se_cubrio(esc: Escenario) -> None:
    with pytest.raises(LaboratorioCerrado):
        esc.reservar(en(3, 14), en(3, 15))


def test_e4_dos_turnos_seguidos_cubren_la_franja(esc: Escenario) -> None:
    reserva = esc.reservar(en(2, 11), en(2, 13))

    assert reserva.estado is EstadoReserva.ACTIVA


def test_e4_franja_que_se_sale_del_turno(esc: Escenario) -> None:
    with pytest.raises(LaboratorioCerrado):
        esc.reservar(en(3, 11), en(3, 13))


def test_e5_maquina_fuera_de_servicio(esc: Escenario) -> None:
    with pytest.raises(MaquinaFueraDeServicio):
        esc.reservar(en(2, 9), en(2, 11), maquina="M3")


def test_e6_maquina_ya_reservada_por_otro(esc: Escenario) -> None:
    esc.reservar(en(2, 9), en(2, 11), estudiante="est2")

    with pytest.raises(MaquinaOcupada):
        esc.reservar(en(2, 10), en(2, 12))


def test_e7_el_estudiante_ya_tiene_una_reserva_activa(esc: Escenario) -> None:
    esc.reservar(en(2, 9), en(2, 10))

    with pytest.raises(ReservaActivaExistente):
        esc.reservar(en(3, 9), en(3, 10), maquina="M2")


def _finalizada(id: str, inicio: datetime, horas: float) -> Reserva:
    return Reserva(
        id,
        "est1",
        "L1",
        "M2",
        Franja(inicio, inicio + timedelta(hours=horas)),
        EstadoReserva.FINALIZADA,
    )


def test_e8_no_se_acumulan_mas_de_seis_horas_en_la_semana() -> None:
    esc = Escenario([_finalizada("R1", en(0, 8), 2), _finalizada("R2", en(1, 8), 2),
                     _finalizada("R3", en(1, 12), 1.5)])

    with pytest.raises(CuotaSemanalExcedida):
        esc.reservar(en(2, 9), en(2, 10))


def test_e8_llegar_exactamente_a_seis_horas_se_permite() -> None:
    esc = Escenario([_finalizada("R1", en(0, 8), 2), _finalizada("R2", en(1, 8), 2),
                     _finalizada("R3", en(1, 12), 1.5)])

    reserva = esc.reservar(en(2, 9), en(2, 9, 30))
    assert reserva.estado is EstadoReserva.ACTIVA
