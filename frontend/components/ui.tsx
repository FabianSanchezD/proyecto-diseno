import type { ReactNode } from "react";

export type Tono = "exito" | "alerta" | "error" | "info" | "neutro";

export function cx(...clases: (string | false | null | undefined)[]): string {
  return clases.filter(Boolean).join(" ");
}

export const boton = {
  base: "inline-flex min-h-11 items-center justify-center gap-2 rounded-lg border px-4 py-2.5 font-semibold no-underline transition-colors cursor-pointer disabled:cursor-not-allowed",
  primario: "border-transparent bg-primario text-white hover:bg-primario-oscuro disabled:bg-slate-400",
  secundario: "border-borde bg-white text-primario hover:bg-primario-suave",
  peligro: "border-transparent bg-error text-white hover:bg-red-800 disabled:bg-slate-400",
};

export const campo =
  "w-full min-h-11 rounded-lg border border-borde bg-white px-2.5 py-2 text-base disabled:bg-slate-100 disabled:text-texto-suave";

export function Tarjeta({
  children,
  className,
  ...resto
}: { children: ReactNode; className?: string } & React.HTMLAttributes<HTMLElement>) {
  return (
    <section
      className={cx("rounded-xl border border-borde bg-white p-5 shadow-tarjeta", className)}
      {...resto}
    >
      {children}
    </section>
  );
}

const tonosInsignia: Record<Tono, string> = {
  exito: "bg-exito-suave text-exito",
  alerta: "bg-alerta-suave text-alerta",
  error: "bg-error-suave text-error",
  info: "bg-primario-suave text-primario",
  neutro: "bg-slate-100 text-texto-suave",
};

export function Insignia({ tono, children }: { tono: Tono; children: ReactNode }) {
  return (
    <span className={cx("inline-block rounded-full px-2.5 py-0.5 text-xs font-semibold", tonosInsignia[tono])}>
      {children}
    </span>
  );
}

const tonosAviso: Record<Tono, string> = {
  exito: "bg-exito-suave border-exito",
  alerta: "bg-alerta-suave border-alerta",
  error: "bg-error-suave border-error",
  info: "bg-primario-suave border-primario",
  neutro: "bg-slate-50 border-borde",
};

export function Aviso({
  tono,
  children,
  className,
  ...resto
}: { tono: Tono; children: ReactNode; className?: string } & React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cx("rounded-lg border-l-4 px-3.5 py-3", tonosAviso[tono], className)} {...resto}>
      {children}
    </div>
  );
}

export function BarraProgreso({
  valor,
  maximo,
  alerta = false,
  etiqueta,
}: {
  valor: number;
  maximo: number;
  alerta?: boolean;
  etiqueta: string;
}) {
  const porcentaje = Math.min(100, (valor / maximo) * 100);
  return (
    <div
      className="h-2.5 overflow-hidden rounded-full bg-slate-200"
      role="progressbar"
      aria-label={etiqueta}
      aria-valuemin={0}
      aria-valuemax={maximo}
      aria-valuenow={valor}
    >
      <span
        className={cx("block h-full", alerta ? "bg-alerta" : "bg-primario")}
        style={{ width: `${porcentaje}%` }}
      />
    </div>
  );
}

export function Encabezado({ titulo, subtitulo }: { titulo: string; subtitulo?: ReactNode }) {
  return (
    <div className="mb-6">
      <h1 className="mb-1 text-2xl font-bold">{titulo}</h1>
      {subtitulo && <p className="text-texto-suave">{subtitulo}</p>}
    </div>
  );
}
