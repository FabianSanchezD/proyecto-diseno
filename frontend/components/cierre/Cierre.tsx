"use client";

// CU-03 Cerrar mes: vista previa, confirmación y archivo para Becas.

import { useMemo, useRef, useState } from "react";
import { Aviso, Insignia, Tarjeta, boton, cx } from "@/components/ui";
import { INCIDENCIAS_NOVIEMBRE, TARIFARIO } from "@/lib/datos";
import { buscarAsistente, horasTexto, moneda } from "@/lib/formato";
import { archivoBecas, calcularCierre } from "@/lib/reglas";

export function Cierre() {
  const lineas = useMemo(() => calcularCierre(), []);
  const [cerrado, setCerrado] = useState(false);
  const [entiendo, setEntiendo] = useState(false);
  const dialogo = useRef<HTMLDialogElement>(null);
  const descargar = useRef<HTMLButtonElement>(null);

  const suma = (clave: "base" | "recargo" | "sinPago" | "monto") =>
    lineas.reduce((s, l) => s + l[clave], 0);

  function confirmarCierre() {
    setCerrado(true);
    dialogo.current?.close();
    requestAnimationFrame(() => descargar.current?.focus());
  }

  function descargarArchivo() {
    const blob = new Blob([archivoBecas(lineas)], { type: "text/csv;charset=utf-8" });
    const enlace = Object.assign(document.createElement("a"), {
      href: URL.createObjectURL(blob),
      download: "becas-2026-11.csv",
    });
    enlace.click();
    URL.revokeObjectURL(enlace.href);
  }

  const th = "px-3 py-2.5 text-left text-xs font-semibold uppercase tracking-wide text-texto-suave";
  const td = "px-3 py-2.5 border-b border-borde";

  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-2">
        <Tarjeta aria-labelledby="titulo-periodo">
          <h2 id="titulo-periodo" className="mb-3 text-lg font-semibold">Periodo</h2>
          <div className="flex items-center justify-between gap-3">
            <strong className="text-xl">Noviembre 2026</strong>
            <Insignia tono={cerrado ? "exito" : "alerta"}>{cerrado ? "Cerrado" : "Pendiente de cierre"}</Insignia>
          </div>
          <p className="mt-2 text-sm text-texto-suave">
            El mes terminó el 30 de noviembre. Se cierra el primer día del mes siguiente.
          </p>
        </Tarjeta>
        <Tarjeta aria-labelledby="titulo-tarifas">
          <h2 id="titulo-tarifas" className="mb-3 text-lg font-semibold">Tarifas vigentes</h2>
          <p>Categoría A: <strong>{moneda(TARIFARIO.A)}</strong> por hora</p>
          <p>Categoría B: <strong>{moneda(TARIFARIO.B)}</strong> por hora</p>
          <p>Recargo nocturno (desde las 18:00) y fin de semana: <strong>{TARIFARIO.recargo} %</strong></p>
          <p className="mt-2 text-sm text-texto-suave">
            Las fija la Coordinación de Soporte. Cada turno usa la tarifa vigente en su fecha.
          </p>
        </Tarjeta>
      </div>

      <Tarjeta aria-labelledby="titulo-vista">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 id="titulo-vista" className="text-lg font-semibold">
            {cerrado ? "Resultado del cierre" : "Vista previa del cálculo"}
          </h2>
          {cerrado ? (
            <button ref={descargar} type="button" className={cx(boton.base, boton.secundario)} onClick={descargarArchivo}>
              Descargar archivo para Becas
            </button>
          ) : (
            <button
              type="button"
              className={cx(boton.base, boton.primario)}
              onClick={() => { setEntiendo(false); dialogo.current?.showModal(); }}
            >
              Cerrar noviembre…
            </button>
          )}
        </div>

        <div className="mb-4 space-y-3">
          {cerrado && (
            <Aviso tono="exito">
              <strong>Mes cerrado.</strong> Se notificó al coordinador de Soporte sobre las alertas. El archivo para
              Becas está listo.
            </Aviso>
          )}
          {lineas.filter((l) => l.sinPago > 0).map((l) => (
            <Aviso key={l.asistente.id} tono="alerta">
              <strong>{l.asistente.nombre}</strong> trabajó {horasTexto(l.sinPago)} sobre su tope semanal de{" "}
              {horasTexto(l.asistente.tope)}. Quedan registradas y sin pagar.
            </Aviso>
          ))}
          {INCIDENCIAS_NOVIEMBRE.map((i) => (
            <Aviso key={i.texto} tono="error">
              <strong>{buscarAsistente(i.asistente).nombre}:</strong> {i.texto}
            </Aviso>
          ))}
        </div>

        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-[0.95rem] tabular-nums">
            <caption className="sr-only">Pago por asistente, noviembre 2026</caption>
            <thead className="border-b border-borde">
              <tr>
                <th scope="col" className={th}>Asistente</th>
                <th scope="col" className={th}>Carné</th>
                <th scope="col" className={th}>Cat.</th>
                <th scope="col" className={cx(th, "text-right")}>Horas base</th>
                <th scope="col" className={cx(th, "text-right")}>Horas con recargo</th>
                <th scope="col" className={cx(th, "text-right")}>Sobre el tope (sin pago)</th>
                <th scope="col" className={cx(th, "text-right")}>Monto</th>
              </tr>
            </thead>
            <tbody>
              {lineas.map((l) => (
                <tr key={l.asistente.id} className={l.sinPago > 0 ? "bg-alerta-suave" : undefined}>
                  <th scope="row" className={cx(td, "text-left font-semibold")}>{l.asistente.nombre}</th>
                  <td className={td}>{l.asistente.carne}</td>
                  <td className={td}>{l.asistente.categoria}</td>
                  <td className={cx(td, "text-right")}>{horasTexto(l.base)}</td>
                  <td className={cx(td, "text-right")}>{horasTexto(l.recargo)}</td>
                  <td className={cx(td, "text-right")}>
                    {l.sinPago > 0 ? <Insignia tono="alerta">{horasTexto(l.sinPago)}</Insignia> : "0 h"}
                  </td>
                  <td className={cx(td, "text-right")}>{moneda(l.monto)}</td>
                </tr>
              ))}
            </tbody>
            <tfoot className="font-bold">
              <tr>
                <td colSpan={3} className="px-3 py-2.5">Total ({lineas.length} asistentes)</td>
                <td className="px-3 py-2.5 text-right">{horasTexto(suma("base"))}</td>
                <td className="px-3 py-2.5 text-right">{horasTexto(suma("recargo"))}</td>
                <td className="px-3 py-2.5 text-right">{horasTexto(suma("sinPago"))}</td>
                <td className="px-3 py-2.5 text-right">{moneda(suma("monto"))}</td>
              </tr>
            </tfoot>
          </table>
        </div>
      </Tarjeta>

      <dialog
        ref={dialogo}
        aria-labelledby="titulo-dialogo"
        className="m-auto w-[calc(100%-32px)] max-w-md rounded-xl p-6 shadow-2xl"
      >
        <h2 id="titulo-dialogo" className="mb-2 text-lg font-semibold">¿Cerrar noviembre 2026?</h2>
        <p className="mb-3">
          Se guardará el cálculo y se generará el archivo para Becas.{" "}
          <strong>Un mes cerrado no se vuelve a calcular ni se corrige</strong>: cualquier error se arregla por fuera
          del sistema y se deja constancia.
        </p>
        <label className="flex items-start gap-2">
          <input type="checkbox" className="mt-1 size-5" checked={entiendo} onChange={(e) => setEntiendo(e.target.checked)} />
          <span>Revisé la vista previa y las alertas.</span>
        </label>
        <div className="mt-5 flex flex-wrap justify-end gap-2">
          <button type="button" className={cx(boton.base, boton.secundario)} onClick={() => dialogo.current?.close()}>
            Volver
          </button>
          <button type="button" className={cx(boton.base, boton.peligro)} disabled={!entiendo} onClick={confirmarCierre}>
            Cerrar el mes
          </button>
        </div>
      </dialog>
    </div>
  );
}
