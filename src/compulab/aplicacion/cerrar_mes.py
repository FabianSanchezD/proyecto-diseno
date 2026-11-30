"""CU-03 Cerrar el mes y calcular el pago de cada asistente."""

from __future__ import annotations

from dataclasses import dataclass

from compulab.aplicacion.puertos import (
    ExportadorBecas,
    Notificador,
    ProveedorDeTarifas,
    RepositorioAsistentes,
    RepositorioCierres,
    RepositorioTurnos,
    Reloj,
)
from compulab.dominio.cierre import CalculadoraDePago, CierreMensual
from compulab.dominio.errores import MesNoTerminado, MesYaCerrado
from compulab.dominio.tiempo import Periodo


@dataclass(frozen=True)
class ResultadoCierre:
    cierre: CierreMensual
    archivo_becas: str


class CerrarMes:
    def __init__(
        self,
        asistentes: RepositorioAsistentes,
        turnos: RepositorioTurnos,
        cierres: RepositorioCierres,
        tarifas: ProveedorDeTarifas,
        exportador: ExportadorBecas,
        notificador: Notificador,
        reloj: Reloj,
        coordinador_soporte_id: str,
    ) -> None:
        self._asistentes = asistentes
        self._turnos = turnos
        self._cierres = cierres
        self._tarifas = tarifas
        self._exportador = exportador
        self._notificador = notificador
        self._reloj = reloj
        self._coordinador_soporte_id = coordinador_soporte_id

    def ejecutar(self, anio: int, mes: int) -> ResultadoCierre:
        periodo = Periodo(anio, mes)
        ahora = self._reloj.ahora()
        if not periodo.ya_termino(ahora.date()):
            raise MesNoTerminado(f"{periodo} todavia no termina")
        if self._cierres.existe(periodo):
            raise MesYaCerrado(f"{periodo} ya fue cerrado; se corrige por fuera")

        desde, hasta = periodo.rango_de_semanas()
        turnos = self._turnos.entre(desde, hasta)
        ids = {t.asistente_id for t in turnos if t.asistente_id is not None}
        asistentes = {i: self._asistentes.obtener(i) for i in ids}

        lineas, incidencias = CalculadoraDePago.calcular(
            periodo, asistentes, turnos, self._tarifas.vigente_en
        )
        cierre = CierreMensual(periodo, lineas, incidencias, ahora)

        archivo = self._exportador.exportar(cierre)
        self._cierres.guardar(cierre)

        if cierre.requiere_atencion:
            detalle = "; ".join(i.descripcion for i in cierre.incidencias)
            self._notificador.notificar(
                self._coordinador_soporte_id,
                f"Cierre {periodo}: revisar incidencias",
                detalle,
            )
        return ResultadoCierre(cierre, archivo)
