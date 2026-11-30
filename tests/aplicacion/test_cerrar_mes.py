"""CU-03 Cerrar mes: una prueba por poscondicion y por extension."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from compulab.aplicacion.cerrar_mes import CerrarMes
from compulab.dominio.asistente import Categoria
from compulab.dominio.cierre import ENCABEZADO_BECAS, CierreMensual
from compulab.dominio.errores import MesNoTerminado, MesYaCerrado, TarifarioNoDefinido
from compulab.dominio.tarifas import Tarifario
from compulab.dominio.tiempo import Franja, Periodo
from compulab.dominio.turno import EstadoTurno, Marca, Turno
from tests.dobles import (
    ExportadorEspia,
    NotificadorEspia,
    ProveedorDeTarifasFalso,
    RelojFijo,
    RepositorioAsistentesFalso,
    RepositorioCierresFalso,
    RepositorioTurnosFalso,
    nuevo_asistente,
)

NOVIEMBRE = Periodo(2026, 11)
TARIFARIO = Tarifario(date(2026, 7, 1), {Categoria.A: 2000, Categoria.B: 2500}, 50)


def h(dia: int, hora: int, minuto: int = 0, mes: int = 11) -> datetime:
    return datetime(2026, mes, dia, hora, minuto)


def trabajado(
    id: str, asistente: str, inicio: datetime, fin: datetime,
    entrada: datetime | None = None, salida: datetime | None = None,
) -> Turno:
    return Turno(
        id, "L1", Franja(inicio, fin), asistente,
        estado=EstadoTurno.CUBIERTO,
        marca=Marca(entrada or inicio, salida or fin),
    )


def turnos_de_noviembre() -> list[Turno]:
    return [
        # ana (A, tope 10): 3.5 h base reales de 4 programadas, 3 h nocturnas, 2 h de sabado
        trabajado("N1", "ana", h(2, 8), h(2, 12), salida=h(2, 11, 30)),
        trabajado("N2", "ana", h(3, 18), h(3, 21)),
        trabajado("N3", "ana", h(7, 9), h(7, 11)),
        # beto (B, tope 4): 6 h en la misma semana, las ultimas 2 pasan el tope
        trabajado("N4", "beto", h(4, 8), h(4, 11)),
        trabajado("N5", "beto", h(5, 8), h(5, 11)),
        # carla: marco entrada y nunca salida
        Turno("N6", "L1", Franja(h(10, 8), h(10, 12)), "carla",
              estado=EstadoTurno.EN_CURSO, marca=Marca(h(10, 8))),
        # dani: el turno no se cubrio
        Turno("N7", "L1", Franja(h(12, 8), h(12, 12)), "dani", estado=EstadoTurno.NO_CUBIERTO),
        # eva (A, tope 4): semana partida; uso su tope el 30 de octubre
        trabajado("O1", "eva", h(30, 8, mes=10), h(30, 12, mes=10)),
        trabajado("N8", "eva", h(1, 10), h(1, 12)),
    ]


class Escenario:
    def __init__(
        self,
        turnos: list[Turno] | None = None,
        ahora: datetime = datetime(2026, 12, 1, 6, 0),
        tarifarios: list[Tarifario] | None = None,
    ) -> None:
        self.cierres = RepositorioCierresFalso()
        self.exportador = ExportadorEspia()
        self.notificador = NotificadorEspia()
        self.caso = CerrarMes(
            RepositorioAsistentesFalso(
                [
                    nuevo_asistente("ana", tope=10, categoria=Categoria.A),
                    nuevo_asistente("beto", tope=4, categoria=Categoria.B),
                    nuevo_asistente("carla"),
                    nuevo_asistente("dani"),
                    nuevo_asistente("eva", tope=4, categoria=Categoria.A),
                ]
            ),
            RepositorioTurnosFalso(turnos_de_noviembre() if turnos is None else turnos),
            self.cierres,
            ProveedorDeTarifasFalso(tarifarios or [TARIFARIO]),
            self.exportador,
            self.notificador,
            RelojFijo(ahora),
            coordinador_soporte_id="sop",
        )

    def cerrar(self) -> CierreMensual:
        return self.caso.ejecutar(2026, 11).cierre


@pytest.fixture
def esc() -> Escenario:
    return Escenario()


# Poscondiciones


def test_p1_queda_registrado_un_cierre_inmutable_del_periodo(esc: Escenario) -> None:
    cierre = esc.cerrar()

    assert esc.cierres.cierres[NOVIEMBRE] is cierre
    assert isinstance(cierre.lineas, tuple)
    with pytest.raises(AttributeError):
        cierre.lineas = ()  # type: ignore[misc]


def test_p2_una_linea_por_asistente_con_horas_reales_de_sus_marcas(esc: Escenario) -> None:
    cierre = esc.cerrar()

    assert {l.asistente_id for l in cierre.lineas} == {"ana", "beto", "eva"}
    assert cierre.linea_de("ana").horas_pagadas == Decimal("8.50")  # no 9 programadas


def test_p3_nocturnas_y_fin_de_semana_con_recargo(esc: Escenario) -> None:
    ana = esc.cerrar().linea_de("ana")

    assert ana.horas_base == Decimal("3.50")
    assert ana.horas_recargo == Decimal("5.00")
    assert ana.monto == Decimal("22000.00")  # 3.5 x 2000 + 5 x 3000


def test_p4_horas_sobre_el_tope_quedan_registradas_y_sin_pagar(esc: Escenario) -> None:
    beto = esc.cerrar().linea_de("beto")

    assert beto.horas_no_pagadas == Decimal("2.00")
    assert beto.horas_pagadas == Decimal("4.00")
    assert beto.monto == Decimal("10000.00")


def test_p5_se_genera_el_archivo_para_becas_con_una_fila_por_linea(esc: Escenario) -> None:
    resultado = esc.caso.ejecutar(2026, 11)

    assert resultado.archivo_becas == "becas-2026-11.csv"
    (exportado,) = esc.exportador.exportados
    filas = exportado.filas_para_becas()
    assert filas[0] == ENCABEZADO_BECAS
    assert len(filas) == 1 + len(exportado.lineas)


def test_p6_se_avisa_al_coordinador_de_soporte_si_hay_horas_sin_pagar(esc: Escenario) -> None:
    esc.cerrar()

    (aviso,) = esc.notificador.para("sop")
    assert "sin pagar" in aviso[2]


def test_p6_sin_incidencias_no_se_molesta_al_coordinador() -> None:
    esc = Escenario([trabajado("N1", "ana", h(2, 8), h(2, 12))])
    esc.cerrar()

    assert esc.notificador.enviados == []


# Extensiones


def test_e1_no_se_cierra_un_mes_que_no_ha_terminado() -> None:
    esc = Escenario(ahora=datetime(2026, 11, 30, 23, 59))

    with pytest.raises(MesNoTerminado):
        esc.cerrar()
    assert esc.cierres.cierres == {}


def test_e2_un_mes_cerrado_no_se_vuelve_a_calcular(esc: Escenario) -> None:
    primero = esc.cerrar()

    with pytest.raises(MesYaCerrado):
        esc.cerrar()
    assert esc.cierres.cierres[NOVIEMBRE] is primero
    assert len(esc.exportador.exportados) == 1


def test_e3_sin_tarifario_vigente_no_se_cierra() -> None:
    esc = Escenario(
        tarifarios=[Tarifario(date(2026, 12, 1), {Categoria.A: 1, Categoria.B: 1}, 0)]
    )

    with pytest.raises(TarifarioNoDefinido):
        esc.cerrar()
    assert esc.cierres.cierres == {}
    assert esc.exportador.exportados == []


def test_e4_entrada_sin_salida_no_se_paga_y_queda_como_incidencia(esc: Escenario) -> None:
    cierre = esc.cerrar()

    assert "carla" not in {l.asistente_id for l in cierre.lineas}
    assert any(i.turno_id == "N6" for i in cierre.incidencias)


def test_e5_un_turno_no_cubierto_no_genera_pago(esc: Escenario) -> None:
    cierre = esc.cerrar()

    assert "dani" not in {l.asistente_id for l in cierre.lineas}


def test_e6_semana_partida_entre_dos_meses_usa_el_tope_de_la_semana_completa(
    esc: Escenario,
) -> None:
    eva = esc.cerrar().linea_de("eva")

    assert eva.horas_no_pagadas == Decimal("2.00")
    assert eva.monto == Decimal("0.00")


def test_e7_cada_turno_usa_la_tarifa_vigente_en_su_fecha() -> None:
    nuevo = Tarifario(date(2026, 11, 3), {Categoria.A: 3000, Categoria.B: 3000}, 0)
    esc = Escenario(
        [trabajado("N1", "ana", h(2, 8), h(2, 10)), trabajado("N2", "ana", h(4, 8), h(4, 10))],
        tarifarios=[TARIFARIO, nuevo],
    )

    assert esc.cerrar().linea_de("ana").monto == Decimal("10000.00")  # 2 x 2000 + 2 x 3000
