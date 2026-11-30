"use client";

import { cx } from "@/components/ui";
import { DIAS, DIAS_CORTOS, type Franja, type Turno } from "@/lib/datos";
import { buscarAsistente, hora } from "@/lib/formato";

const HORA_INICIO = 7;
const HORA_FIN = 22;
const ALTO_HORA = 34; // px
const HORAS = Array.from({ length: HORA_FIN - HORA_INICIO }, (_, i) => HORA_INICIO + i);

function posicion(f: Franja) {
  return {
    top: (f.desde - HORA_INICIO) * ALTO_HORA,
    height: (f.hasta - f.desde) * ALTO_HORA - 2,
  };
}

export function Rejilla({
  turnos,
  propuesta,
  conError,
  ultimo,
  alElegir,
}: {
  turnos: Turno[];
  propuesta: Franja;
  conError: boolean;
  ultimo: string | null;
  alElegir: (dia: number, hora: number) => void;
}) {
  return (
    <div className="overflow-x-auto rounded-xl border border-borde bg-white">
      <div className="grid min-w-[700px] grid-cols-[52px_repeat(7,minmax(90px,1fr))]">
        <div className="border-b border-borde bg-slate-50" />
        {DIAS_CORTOS.map((d) => (
          <div key={d} className="border-b border-borde bg-slate-50 px-1 py-2 text-center text-sm font-semibold">{d}</div>
        ))}

        <div className="relative">
          {HORAS.map((h) => (
            <div key={h} style={{ height: ALTO_HORA }} className="-translate-y-2 pr-1.5 text-right text-xs text-texto-suave">
              {hora(h)}
            </div>
          ))}
        </div>

        {DIAS.map((nombreDia, dia) => (
          <div key={nombreDia} className="relative border-l border-borde">
            {HORAS.map((h) => (
              <button
                key={h}
                type="button"
                style={{ height: ALTO_HORA }}
                className="block w-full border-b border-dashed border-slate-100 hover:bg-primario-suave"
                title={`Proponer turno el ${nombreDia} a las ${hora(h)}`}
                aria-label={`Proponer turno el ${nombreDia} a las ${hora(h)}`}
                onClick={() => alElegir(dia, h)}
              />
            ))}
            {turnos
              .filter((t) => t.dia === dia)
              .map((t) => (
                <div
                  key={t.id}
                  style={posicion(t)}
                  className={cx(
                    "pointer-events-none absolute inset-x-1 overflow-hidden rounded-md border-l-4 px-1.5 py-1 text-xs leading-tight",
                    t.estado === "vacante"
                      ? "border-alerta bg-alerta-suave"
                      : t.id === ultimo
                        ? "border-exito bg-exito-suave"
                        : "border-primario bg-primario-suave",
                  )}
                >
                  <b>{t.asistente ? buscarAsistente(t.asistente).nombre.split(" ")[0] : "Vacante"}</b>
                  <br />
                  {hora(t.desde)} a {hora(t.hasta)}
                </div>
              ))}
            {propuesta.dia === dia && propuesta.hasta > propuesta.desde && (
              <div
                style={posicion(propuesta)}
                className={cx(
                  "pointer-events-none absolute inset-x-1 rounded-md border-2 border-dashed bg-white/70 px-1.5 py-1 text-xs",
                  conError ? "border-error" : "border-primario",
                )}
              >
                <b>Propuesta</b>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
