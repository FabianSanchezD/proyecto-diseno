"""Comportamiento de las entidades: transiciones de estado y reglas."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest

from compulab.dominio.asistente import EstadoAsistente
from compulab.dominio.errores import (
    EstadoInvalido,
    OfertaNoDisponible,
    TopeSemanalExcedido,
    TraslapeDeTurno,
)
from compulab.dominio.laboratorio import Maquina
from compulab.dominio.oferta import EstadoOferta, OfertaDeTurno
from compulab.dominio.reserva import EstadoReserva, PoliticaDeReservas, Reserva
from compulab.dominio.tiempo import Franja
from compulab.dominio.turno import EstadoTurno, Turno
from tests.dobles import en, nuevo_asistente


def turno(id: str = "T1", dia: int = 2, desde: int = 8, hasta: int = 12, quien: str = "ana") -> Turno:
    return Turno(id, "L1", Franja(en(dia, desde), en(dia, hasta)), quien)


# Turno y marcas


def test_marcas_de_entrada_y_salida_registran_lo_real() -> None:
    t = turno()
    t.marcar_entrada(en(2, 8, 10))
    t.marcar_salida(en(2, 11, 40))

    assert t.estado is EstadoTurno.CUBIERTO
    assert t.horas_trabajadas == Decimal("3.5")


def test_turno_que_termina_sin_entrada_queda_no_cubierto() -> None:
    t = turno()

    assert t.cerrar_si_no_se_cubrio(en(2, 11)) is False
    assert t.cerrar_si_no_se_cubrio(en(2, 12)) is True
    assert t.estado is EstadoTurno.NO_CUBIERTO
    assert t.esta_vigente is False


def test_baja_del_asistente_deja_el_turno_vacante() -> None:
    ana = nuevo_asistente()
    t = turno()
    ana.dar_de_baja()
    t.quedar_vacante()

    assert ana.estado is EstadoAsistente.DADO_DE_BAJA
    assert t.estado is EstadoTurno.VACANTE and t.asistente_id is None
    with pytest.raises(EstadoInvalido):
        ana.renunciar()


def test_recargo_para_turnos_nocturnos_y_de_fin_de_semana() -> None:
    assert turno(desde=18, hasta=21).lleva_recargo
    assert turno(dia=6, desde=9, hasta=11).lleva_recargo
    assert not turno(desde=8, hasta=12).lleva_recargo


# Ofertas de cambio


def test_oferta_tomada_y_aprobada_transfiere_el_turno() -> None:
    t = turno()
    oferta = OfertaDeTurno("O1", t, ofrecida_en=en(0, 8))
    oferta.tomar("beto", en(0, 9))
    oferta.aprobar(nuevo_asistente("beto"), [])

    assert oferta.estado is EstadoOferta.APROBADA
    assert t.asistente_id == "beto" and t.estado is EstadoTurno.ASIGNADO


def test_al_aprobar_se_vuelve_a_revisar_el_traslape() -> None:
    oferta = OfertaDeTurno("O1", turno(), ofrecida_en=en(0, 8))
    oferta.tomar("beto", en(0, 9))

    with pytest.raises(TraslapeDeTurno):
        oferta.aprobar(nuevo_asistente("beto"), [turno("X", quien="beto", desde=10, hasta=14)])


def test_al_aprobar_se_vuelve_a_revisar_el_tope() -> None:
    oferta = OfertaDeTurno("O1", turno(), ofrecida_en=en(0, 8))
    oferta.tomar("beto", en(0, 9))

    with pytest.raises(TopeSemanalExcedido):
        oferta.aprobar(nuevo_asistente("beto", tope=5), [turno("X", dia=0, quien="beto")])


def test_oferta_vence_24_horas_antes_y_el_turno_vuelve() -> None:
    t = turno()
    oferta = OfertaDeTurno("O1", t, ofrecida_en=en(0, 8))

    assert oferta.vencer_si_corresponde(en(1, 8)) is True
    assert oferta.estado is EstadoOferta.VENCIDA
    assert t.estado is EstadoTurno.ASIGNADO and t.asistente_id == "ana"


def test_no_se_retira_una_oferta_ya_tomada() -> None:
    oferta = OfertaDeTurno("O1", turno(), ofrecida_en=en(0, 8))
    oferta.tomar("beto", en(0, 9))

    with pytest.raises(OfertaNoDisponible):
        oferta.retirar()


def test_rechazo_devuelve_el_turno_a_quien_lo_ofrecio() -> None:
    t = turno()
    oferta = OfertaDeTurno("O1", t, ofrecida_en=en(0, 8))
    oferta.tomar("beto", en(0, 9))
    oferta.rechazar()

    assert t.asistente_id == "ana" and t.estado is EstadoTurno.ASIGNADO


# Reservas


def test_llegada_dentro_de_la_tolerancia_pone_la_reserva_en_uso() -> None:
    r = Reserva("R1", "est", "L1", "M1", Franja(en(2, 9), en(2, 11)))
    r.registrar_llegada(en(2, 9, 14))

    assert r.estado is EstadoReserva.EN_USO
    assert r.liberar_si_no_se_presento(en(2, 10)) is False


def test_maquina_fuera_de_servicio_cancela_reservas_futuras() -> None:
    m = Maquina("M1", "L1")
    r = Reserva("R1", "est", "L1", "M1", Franja(en(2, 9), en(2, 11)))
    m.marcar_fuera_de_servicio()
    r.cancelar("maquina fuera de servicio")

    assert r.estado is EstadoReserva.CANCELADA
    assert r.cuenta_para_la_cuota is False
    m.marcar_reparada()
    assert m.en_servicio


def test_laboratorio_abierto_requiere_cobertura_sin_huecos() -> None:
    turnos = [turno("A", desde=8, hasta=10), turno("B", desde=11, hasta=13)]

    assert PoliticaDeReservas.laboratorio_abierto_durante(
        Franja(en(2, 8), en(2, 10)), turnos
    )
    assert not PoliticaDeReservas.laboratorio_abierto_durante(
        Franja(en(2, 9), en(2, 12)), turnos
    )
    assert en(2, 9) + timedelta(minutes=15) == Reserva(
        "R", "e", "L1", "M1", Franja(en(2, 9), en(2, 10))
    ).plazo_de_presentacion
