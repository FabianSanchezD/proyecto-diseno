import { BarraProgreso, cx } from "@/components/ui";
import type { Verificacion } from "@/lib/reglas";

export function Verificaciones({ lista }: { lista: Verificacion[] }) {
  return (
    <ul aria-live="polite" className="divide-y divide-borde">
      {lista.map((v) => (
        <li key={v.clave} className="flex gap-2.5 py-2">
          <span
            aria-hidden="true"
            className={cx("w-5 flex-none text-center font-bold", v.ok ? (v.advertencia ? "text-alerta" : "text-exito") : "text-error")}
          >
            {v.ok ? (v.advertencia ? "!" : "✓") : "✕"}
          </span>
          <div className="flex-1">
            <strong>{v.titulo}</strong>
            <span className="sr-only">{v.ok ? ": cumple" : ": no cumple"}</span>
            <small className="block text-texto-suave">{v.detalle}</small>
            {v.progreso && (
              <div className="mt-1.5">
                <BarraProgreso
                  valor={v.progreso.nuevo}
                  maximo={v.progreso.tope}
                  alerta={!v.ok}
                  etiqueta="Horas de la semana"
                />
              </div>
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}
