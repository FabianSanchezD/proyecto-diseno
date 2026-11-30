"""Invariantes verificadas en el constructor de las clases de dominio."""

from __future__ import annotations

from datetime import date, datetime, time

import pytest

from compulab.dominio.asistente import Asistente, BloqueDisponible, Categoria
from compulab.dominio.cierre import CierreMensual, LineaDePago
from compulab.dominio.errores import DatoInvalido, DuracionExcedida, FranjaInvalida
from compulab.dominio.laboratorio import Laboratorio, Maquina
from compulab.dominio.reserva import Reserva
from compulab.dominio.tarifas import CatalogoDeTarifas, Tarifario
from compulab.dominio.tiempo import Franja, Periodo, Semana
from compulab.dominio.turno import Marca, Turno
from compulab.dominio.usuarios import Rol, Usuario
from tests.dobles import disponibilidad_completa, en


def test_franja_exige_fin_posterior_al_inicio() -> None:
    with pytest.raises(FranjaInvalida):
        Franja(en(0, 10), en(0, 10))


def test_semana_empieza_en_lunes() -> None:
    with pytest.raises(DatoInvalido):
        Semana(date(2026, 12, 8))


def test_periodo_con_mes_valido() -> None:
    with pytest.raises(DatoInvalido):
        Periodo(2026, 13)


def test_bloque_disponible_valida_dia_y_horas() -> None:
    with pytest.raises(DatoInvalido):
        BloqueDisponible(7, time(8), time(10))
    with pytest.raises(DatoInvalido):
        BloqueDisponible(0, time(10), time(8))


@pytest.mark.parametrize("tope", [0, -5, "abc"])
def test_asistente_con_tope_positivo(tope: object) -> None:
    with pytest.raises(DatoInvalido):
        Asistente("a", "Ana", "2024", Categoria.A, tope, disponibilidad_completa())  # type: ignore[arg-type]


def test_asistente_declara_al_menos_un_bloque() -> None:
    with pytest.raises(DatoInvalido):
        Asistente("a", "Ana", "2024", Categoria.A, 10, [])


def test_asistente_no_expone_atributos_para_escribir() -> None:
    ana = Asistente("a", "Ana", "2024", Categoria.A, 10, disponibilidad_completa())
    with pytest.raises(AttributeError):
        ana.tope_horas_semanales = 99  # type: ignore[misc]


def test_coordinador_de_laboratorio_tiene_laboratorio() -> None:
    with pytest.raises(DatoInvalido):
        Usuario("c", "Coord", Rol.COORDINADOR_LABORATORIO)


def test_laboratorio_sin_maquinas_repetidas() -> None:
    with pytest.raises(DatoInvalido):
        Laboratorio("L1", "Lab", "Cartago", ["M1", "M1"])
    with pytest.raises(DatoInvalido):
        Laboratorio("L1", "Lab", "Cartago", [])


def test_maquina_pertenece_a_un_laboratorio() -> None:
    with pytest.raises(DatoInvalido):
        Maquina("M1", "")


def test_turno_siempre_tiene_responsable() -> None:
    with pytest.raises(DatoInvalido):
        Turno("T1", "L1", Franja(en(0, 8), en(0, 12)), "")


def test_turno_ocurre_en_un_solo_dia() -> None:
    with pytest.raises(FranjaInvalida):
        Turno("T1", "L1", Franja(en(0, 20), en(1, 2)), "ana")


def test_marca_con_salida_posterior_a_la_entrada() -> None:
    with pytest.raises(DatoInvalido):
        Marca(en(0, 10), en(0, 9))


def test_reserva_de_mas_de_dos_horas_no_existe() -> None:
    with pytest.raises(DuracionExcedida):
        Reserva("R1", "est", "L1", "M1", Franja(en(0, 8), en(0, 10, 30)))


def test_tarifario_con_todas_las_categorias() -> None:
    with pytest.raises(DatoInvalido):
        Tarifario(date(2026, 1, 1), {Categoria.A: 1000}, 50)
    with pytest.raises(DatoInvalido):
        Tarifario(date(2026, 1, 1), {Categoria.A: 1000, Categoria.B: 1000}, -1)


def test_catalogo_sin_dos_tarifarios_el_mismo_dia() -> None:
    t = Tarifario(date(2026, 1, 1), {Categoria.A: 1, Categoria.B: 1}, 0)
    with pytest.raises(DatoInvalido):
        CatalogoDeTarifas([t, t])


def test_linea_de_pago_sin_negativos() -> None:
    from decimal import Decimal

    with pytest.raises(DatoInvalido):
        LineaDePago("a", "1", "Ana", Categoria.A, Decimal(-1), Decimal(0), Decimal(0), Decimal(0))


def test_cierre_no_existe_antes_de_que_termine_el_mes() -> None:
    with pytest.raises(DatoInvalido):
        CierreMensual(Periodo(2026, 11), [], [], datetime(2026, 11, 30, 12, 0))
