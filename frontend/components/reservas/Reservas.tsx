"use client";

// CU-02 Reservar máquina: flujo en tres pasos pensado para el celular.

import { useEffect, useRef, useState, type ReactNode } from "react";
import { useToast } from "@/components/Toast";
import { Aviso, BarraProgreso, Tarjeta, boton, campo, cx } from "@/components/ui";
import { DIAS, DIAS_CORTOS, ESTUDIANTE, LABORATORIOS, RESERVAS, TURNOS, type Franja, type Reserva } from "@/lib/datos";
import { buscarLaboratorio, hora, horasTexto, numeroMaquina, opcionesDeHora } from "@/lib/formato";
import { CUOTA_SEMANAL, DURACION_MAXIMA, estadoMaquina, laboratorioAbierto } from "@/lib/reglas";

const DIAS_DISPONIBLES = [2, 3, 4, 5]; // hoy es miércoles en la demo
const ETIQUETA_ESTADO = { libre: "Libre", ocupada: "Ocupada", danada: "Dañada" } as const;

function Paso({ numero, children }: { numero: number; children: ReactNode }) {
  return (
    <div className="mt-5 mb-3 flex items-center gap-2.5 first:mt-0">
      <b className="grid size-7 place-items-center rounded-full bg-primario text-sm text-white">{numero}</b>
      <h2 className="text-lg font-semibold">{children}</h2>
    </div>
  );
}

function Chip({ activo, onClick, children }: { activo: boolean; onClick: () => void; children: ReactNode }) {
  return (
    <button
      type="button"
      aria-pressed={activo}
      onClick={onClick}
      className={cx(
        "min-h-10 rounded-full border px-3.5 py-2",
        activo ? "border-primario bg-primario text-white" : "border-borde bg-white hover:bg-primario-suave",
      )}
    >
      {children}
    </button>
  );
}

export function Reservas() {
  const toast = useToast();
  const [reservas, setReservas] = useState<Reserva[]>(RESERVAS);
  const [horasSemana, setHorasSemana] = useState(ESTUDIANTE.horasSemana);
  const [activa, setActiva] = useState<Reserva | null>(null);
  const [confirmada, setConfirmada] = useState(false);
  const [lab, setLab] = useState("L1");
  const [dia, setDia] = useState(2);
  const [inicio, setInicio] = useState(9);
  const [duracion, setDuracion] = useState(1);
  const [maquina, setMaquina] = useState<number | null>(null);
  const confirmacion = useRef<HTMLElement>(null);

  useEffect(() => {
    if (confirmada) confirmacion.current?.focus();
  }, [confirmada]);

  const franja: Franja = { dia, desde: inicio, hasta: inicio + duracion };
  const estadoLab = laboratorioAbierto(lab, franja, TURNOS);
  const laboratorio = buscarLaboratorio(lab);

  // Valida en el mismo orden que PoliticaDeReservas y explica en lenguaje simple.
  let problema: string | null = null;
  if (duracion > DURACION_MAXIMA) problema = "Una reserva no puede pasar de 2 horas.";
  else if (!estadoLab.abierto) problema = "El laboratorio estará cerrado en parte de esa franja: no hay asistente de turno.";
  else if (activa) problema = "Ya tenés una reserva activa. Solo se permite una a la vez.";
  else if (horasSemana + duracion > CUOTA_SEMANAL)
    problema = `Te quedan ${horasTexto(CUOTA_SEMANAL - horasSemana)} esta semana. Elegí una duración menor.`;

  const maquinas = Array.from({ length: laboratorio.maquinas }, (_, i) => ({
    numero: i + 1,
    estado: estadoMaquina(lab, i + 1, franja, reservas),
  }));
  const libres = maquinas.filter((m) => m.estado === "libre").length;
  const elegida = maquina !== null && maquinas[maquina - 1]?.estado === "libre" ? maquina : null;

  function reiniciarMaquina<T>(fijar: (v: T) => void) {
    return (v: T) => { fijar(v); setMaquina(null); };
  }

  function reservar() {
    if (elegida === null) return;
    const nueva: Reserva = { lab, maquina: elegida, ...franja, estudiante: ESTUDIANTE.id };
    setReservas((rs) => [...rs, nueva]);
    setActiva(nueva);
    setHorasSemana((h) => h + duracion);
    setConfirmada(true);
  }

  function cancelar() {
    if (!activa) return;
    setReservas((rs) => rs.filter((r) => r !== activa));
    setHorasSemana((h) => h - (activa.hasta - activa.desde));
    setActiva(null);
    setMaquina(null);
    setConfirmada(false);
    toast("Reserva cancelada. La máquina quedó libre.");
  }

  return (
    <div className="mx-auto max-w-lg space-y-4">
      <div>
        <h1 className="mb-1 text-2xl font-bold">Reservar una máquina</h1>
        <p className="text-texto-suave">Hola, {ESTUDIANTE.nombre}. Reservas de hasta 2 h, una a la vez.</p>
      </div>

      <Tarjeta aria-labelledby="titulo-cuota">
        <h2 id="titulo-cuota" className="mb-1 text-lg font-semibold">Tu semana</h2>
        <p className="mb-2">Llevás {horasTexto(horasSemana)} reservadas de {CUOTA_SEMANAL} h esta semana.</p>
        <BarraProgreso valor={horasSemana} maximo={CUOTA_SEMANAL} etiqueta="Horas reservadas esta semana" />
        {activa && (
          <Aviso tono="info" className="mt-3">
            <strong>Reserva activa:</strong> máquina {numeroMaquina(activa.maquina)}, {DIAS[activa.dia]}{" "}
            {hora(activa.desde)} a {hora(activa.hasta)}. Para hacer otra, cancelá esta primero.
          </Aviso>
        )}
      </Tarjeta>

      {confirmada && activa ? (
        <Tarjeta aria-labelledby="titulo-confirmacion">
          <section ref={confirmacion} tabIndex={-1} className="space-y-4 outline-none">
            <Aviso tono="exito"><strong id="titulo-confirmacion">Reserva confirmada</strong></Aviso>
            <p>
              {buscarLaboratorio(activa.lab).nombre}, máquina {numeroMaquina(activa.maquina)}. {DIAS[activa.dia]} de{" "}
              {hora(activa.desde)} a {hora(activa.hasta)}. Te enviamos la confirmación por correo.
            </p>
            <Aviso tono="alerta">
              Llegá antes de las <strong>{hora(activa.desde + 0.25)}</strong>. Si no, la reserva se libera sola y la
              máquina queda para quien llegue.
            </Aviso>
            <div className="grid grid-cols-2 gap-2">
              <button type="button" className={cx(boton.base, boton.secundario)} onClick={cancelar}>Cancelar reserva</button>
              <button type="button" className={cx(boton.base, boton.primario)} onClick={() => { setConfirmada(false); setMaquina(null); }}>
                Listo
              </button>
            </div>
          </section>
        </Tarjeta>
      ) : (
        <Tarjeta>
          <Paso numero={1}>¿Dónde?</Paso>
          <div className="flex flex-wrap gap-2" role="group" aria-label="Laboratorio">
            {LABORATORIOS.map((l) => (
              <Chip key={l.id} activo={l.id === lab} onClick={() => reiniciarMaquina(setLab)(l.id)}>
                {l.nombre.replace("Laboratorio", "Lab")}, {l.campus}
              </Chip>
            ))}
          </div>

          <Paso numero={2}>¿Cuándo?</Paso>
          <div className="flex flex-wrap gap-2" role="group" aria-label="Día">
            {DIAS_DISPONIBLES.map((d) => (
              <Chip key={d} activo={d === dia} onClick={() => reiniciarMaquina(setDia)(d)}>
                {d === 2 ? "Hoy" : DIAS_CORTOS[d]}
              </Chip>
            ))}
          </div>
          <div className="mt-3 flex gap-3">
            <div className="flex-1">
              <label htmlFor="inicio" className="mb-1 block font-semibold">Desde</label>
              <select id="inicio" className={campo} value={inicio} onChange={(e) => reiniciarMaquina(setInicio)(Number(e.target.value))}>
                {opcionesDeHora(7, 21.5).map((h) => <option key={h} value={h}>{hora(h)}</option>)}
              </select>
            </div>
            <div className="flex-1">
              <label htmlFor="duracion" className="mb-1 block font-semibold">Duración</label>
              <select id="duracion" className={campo} value={duracion} onChange={(e) => reiniciarMaquina(setDuracion)(Number(e.target.value))}>
                <option value={0.5}>30 min</option>
                <option value={1}>1 h</option>
                <option value={1.5}>1 h 30 min</option>
                <option value={2}>2 h (máximo)</option>
              </select>
            </div>
          </div>
          <Aviso tono={estadoLab.abierto ? "exito" : "alerta"} className="mt-3" aria-live="polite">
            {estadoLab.abierto ? (
              <><strong>Abierto</strong> de {hora(franja.desde)} a {hora(franja.hasta)}.</>
            ) : (
              <>
                <strong>Cerrado en esa franja.</strong> Horario abierto ese día:{" "}
                {estadoLab.turnos.length
                  ? estadoLab.turnos.map((t) => `${hora(t.desde)} a ${hora(t.hasta)}`).join(", ")
                  : "sin turnos ese día"}.
              </>
            )}
          </Aviso>

          <Paso numero={3}>Elegí una máquina</Paso>
          <p className="mb-2 text-sm text-texto-suave">{libres} de {laboratorio.maquinas} libres en esa franja.</p>
          <div className="grid grid-cols-[repeat(auto-fill,minmax(72px,1fr))] gap-2" role="group" aria-label="Máquinas">
            {maquinas.map(({ numero, estado }) => (
              <button
                key={numero}
                type="button"
                aria-pressed={elegida === numero}
                aria-label={`Máquina ${numero}: ${ETIQUETA_ESTADO[estado]}`}
                disabled={estado !== "libre" || problema !== null}
                onClick={() => setMaquina(numero)}
                className={cx(
                  "flex min-h-16 flex-col items-center justify-center rounded-lg border-2 font-semibold",
                  elegida === numero
                    ? "border-primario bg-primario-suave"
                    : estado === "danada"
                      ? "border-dashed border-borde bg-error-suave text-slate-500"
                      : "border-borde bg-white disabled:bg-slate-100 disabled:text-slate-500",
                  "disabled:cursor-not-allowed",
                )}
              >
                {numeroMaquina(numero)}
                <small className="text-[0.72rem] font-normal text-texto-suave">{ETIQUETA_ESTADO[estado]}</small>
              </button>
            ))}
          </div>

          {problema && <Aviso tono="error" role="alert" className="mt-4">{problema}</Aviso>}
          <button
            type="button"
            className={cx(boton.base, boton.primario, "mt-4 w-full")}
            disabled={problema !== null || elegida === null}
            onClick={reservar}
          >
            {elegida !== null
              ? `Reservar máquina ${numeroMaquina(elegida)}, ${hora(franja.desde)} a ${hora(franja.hasta)}`
              : "Elegí una máquina"}
          </button>
        </Tarjeta>
      )}
    </div>
  );
}
