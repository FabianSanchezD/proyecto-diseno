"use client";

// CU-01 Asignar turno: rejilla semanal y formulario con verificación en vivo.

import { useMemo, useState } from "react";
import { useToast } from "@/components/Toast";
import { Insignia, Tarjeta, boton, campo, cx } from "@/components/ui";
import { ASISTENTES, DIAS, LABORATORIOS, TURNOS, USUARIOS, type Franja, type Turno } from "@/lib/datos";
import { buscarAsistente, hora, horasTexto, opcionesDeHora } from "@/lib/formato";
import { disponibleEn, horasSemana, verificarAsignacion } from "@/lib/reglas";
import { Rejilla } from "./Rejilla";
import { Verificaciones } from "./Verificaciones";

export function Horario() {
  const toast = useToast();
  const [turnos, setTurnos] = useState<Turno[]>(TURNOS);
  const [usuarioId, setUsuarioId] = useState("coord1");
  const usuario = USUARIOS.find((u) => u.id === usuarioId)!;
  const visibles = usuario.laboratorio
    ? LABORATORIOS.filter((l) => l.id === usuario.laboratorio)
    : LABORATORIOS;
  const [labElegido, setLab] = useState("L1");
  const lab = visibles.some((l) => l.id === labElegido) ? labElegido : visibles[0].id;

  const [asistenteId, setAsistenteId] = useState("beto");
  const [franja, setFranja] = useState<Franja>({ dia: 2, desde: 13, hasta: 17 });
  const [acepta, setAcepta] = useState(false);
  const [ultimo, setUltimo] = useState<string | null>(null);
  const [siguiente, setSiguiente] = useState(100);

  const asistente = buscarAsistente(asistenteId);
  const fuera = !disponibleEn(asistente, franja);
  const verificaciones = useMemo(
    () => verificarAsignacion(asistente, franja, turnos, fuera && acepta),
    [asistente, franja, turnos, fuera, acepta],
  );
  const fallas = verificaciones.filter((v) => !v.ok);

  function cambiarFranja(cambios: Partial<Franja>) {
    setFranja((f) => ({ ...f, ...cambios }));
    setAcepta(false);
  }

  function asignar(evento: React.FormEvent) {
    evento.preventDefault();
    const nuevo: Turno = { id: `n${siguiente}`, lab, asistente: asistenteId, ...franja, estado: "asignado" };
    setSiguiente((n) => n + 1);
    setTurnos((ts) => [...ts, nuevo]);
    setUltimo(nuevo.id);
    toast(`Turno asignado a ${asistente.nombre}. Se le notificó.`, {
      texto: "Deshacer",
      alHacer: () => {
        setTurnos((ts) => ts.filter((t) => t.id !== nuevo.id));
        setUltimo(null);
      },
    });
  }

  const atencion = turnos.filter(
    (t) => t.lab === lab && (t.estado === "vacante" || t.estado === "no_cubierto"),
  );

  return (
    <div className="space-y-4">
      <Tarjeta>
        <div className="flex flex-wrap items-end gap-4">
          <div className="min-w-60 flex-1">
            <label htmlFor="usuario" className="mb-1 block font-semibold">Ver como</label>
            <select id="usuario" className={campo} value={usuarioId} onChange={(e) => setUsuarioId(e.target.value)}>
              <option value="coord1">Laura Mena, coordinadora del Laboratorio 1</option>
              <option value="sop">Jorge Solís, coordinador de Soporte</option>
            </select>
          </div>
          <div className="min-w-60 flex-1">
            <label htmlFor="laboratorio" className="mb-1 block font-semibold">Laboratorio</label>
            <select
              id="laboratorio"
              className={campo}
              value={lab}
              disabled={visibles.length === 1}
              onChange={(e) => setLab(e.target.value)}
            >
              {visibles.map((l) => (
                <option key={l.id} value={l.id}>{l.nombre} ({l.campus})</option>
              ))}
            </select>
            <p className="mt-1 text-sm text-texto-suave">
              {usuario.laboratorio
                ? "Solo puede armar el horario de su laboratorio."
                : "Como coordinador de Soporte puede ver y modificar todos."}
            </p>
          </div>
        </div>
      </Tarjeta>

      <div className="grid items-start gap-4 lg:grid-cols-[1fr_340px]">
        <section aria-label="Turnos de la semana" className="space-y-4">
          <ul className="flex flex-wrap gap-4 text-sm text-texto-suave" aria-hidden="true">
            <li className="flex items-center gap-1.5"><span className="size-3 rounded-sm bg-primario" />Asignado</li>
            <li className="flex items-center gap-1.5"><span className="size-3 rounded-sm bg-alerta" />Vacante: sin responsable</li>
            <li className="flex items-center gap-1.5"><span className="size-3 rounded-sm bg-exito" />Recién asignado</li>
            <li className="flex items-center gap-1.5"><span className="size-3 rounded-sm bg-error" />Conflicto en la propuesta</li>
          </ul>
          <Rejilla
            turnos={turnos.filter((t) => t.lab === lab)}
            propuesta={franja}
            conError={fallas.length > 0}
            ultimo={ultimo}
            alElegir={(dia, desde) => cambiarFranja({ dia, desde, hasta: Math.min(desde + 4, 22) })}
          />
          <p className="text-sm text-texto-suave">Haga clic en una hora libre para proponer un turno en ese día y hora.</p>

          <Tarjeta>
            <h2 className="mb-3 text-lg font-semibold">Requiere atención esta semana</h2>
            <ul className="list-disc space-y-1 pl-5">
              {atencion.length === 0 && <li>Todo cubierto.</li>}
              {atencion.map((t) => {
                const cuando = t.dia >= 0
                  ? `${DIAS[t.dia]} ${hora(t.desde)} a ${hora(t.hasta)}`
                  : `Semana pasada, ${hora(t.desde)} a ${hora(t.hasta)}`;
                return t.estado === "vacante" ? (
                  <li key={t.id}><Insignia tono="alerta">Sin asignar</Insignia> {cuando}: el asistente renunció. Reasígnelo.</li>
                ) : (
                  <li key={t.id}><Insignia tono="error">No cubierto</Insignia> {cuando}: nadie marcó entrada, el laboratorio estuvo cerrado.</li>
                );
              })}
            </ul>
          </Tarjeta>
        </section>

        <Tarjeta aria-labelledby="titulo-form">
          <h2 id="titulo-form" className="mb-3 text-lg font-semibold">Asignar turno</h2>
          <form onSubmit={asignar} noValidate className="space-y-3">
            <div>
              <label htmlFor="asistente" className="mb-1 block font-semibold">Asistente</label>
              <select
                id="asistente"
                className={campo}
                value={asistenteId}
                onChange={(e) => { setAsistenteId(e.target.value); setAcepta(false); }}
              >
                {ASISTENTES.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.nombre} (cat. {a.categoria}),{" "}
                    {a.activo ? `${horasTexto(horasSemana(a.id, turnos))} de ${horasTexto(a.tope)}` : "inactivo"}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="dia" className="mb-1 block font-semibold">Día</label>
              <select id="dia" className={campo} value={franja.dia} onChange={(e) => cambiarFranja({ dia: Number(e.target.value) })}>
                {DIAS.map((d, i) => <option key={d} value={i}>{d} {7 + i}</option>)}
              </select>
            </div>
            <div className="flex gap-3">
              <div className="flex-1">
                <label htmlFor="desde" className="mb-1 block font-semibold">Inicio</label>
                <select id="desde" className={campo} value={franja.desde} onChange={(e) => cambiarFranja({ desde: Number(e.target.value) })}>
                  {opcionesDeHora(7, 21.5).map((h) => <option key={h} value={h}>{hora(h)}</option>)}
                </select>
              </div>
              <div className="flex-1">
                <label htmlFor="hasta" className="mb-1 block font-semibold">Fin</label>
                <select id="hasta" className={campo} value={franja.hasta} onChange={(e) => cambiarFranja({ hasta: Number(e.target.value) })}>
                  {opcionesDeHora(7.5, 22).map((h) => <option key={h} value={h}>{hora(h)}</option>)}
                </select>
              </div>
            </div>
            {fuera && (
              <label className="flex items-start gap-2">
                <input type="checkbox" className="mt-1 size-5" checked={acepta} onChange={(e) => setAcepta(e.target.checked)} />
                <span>El asistente aceptó este bloque aunque no lo declaró en su postulación</span>
              </label>
            )}

            <h3 className="pt-2 font-semibold">Verificación de reglas</h3>
            <Verificaciones lista={verificaciones} />

            <button type="submit" className={cx(boton.base, boton.primario, "w-full")} disabled={fallas.length > 0}>
              Asignar turno
            </button>
            {fallas.length > 0 && (
              <p className="text-sm text-texto-suave">
                No se puede asignar todavía: {fallas.map((f) => f.titulo.toLowerCase()).join(", ")}.
              </p>
            )}
          </form>
        </Tarjeta>
      </div>
    </div>
  );
}
