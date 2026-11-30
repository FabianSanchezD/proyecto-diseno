// Espejo en el navegador de las reglas del dominio, para dar retroalimentación
// inmediata. La validación que vale es la del servidor (compulab.dominio);
// aquí solo se previenen errores antes de enviar.

import {
  MAQUINAS_FUERA_DE_SERVICIO,
  MARCAS_NOVIEMBRE,
  TARIFARIO,
  type Asistente,
  type Franja,
  type Reserva,
  type Turno,
} from "./datos";
import { buscarAsistente, buscarLaboratorio, hora, horasTexto } from "./formato";

const VIGENTES = new Set(["asignado", "ofrecido", "en_curso", "cubierto"]);

export function seTraslapan(a: Franja, b: Franja): boolean {
  return a.dia === b.dia && a.desde < b.hasta && b.desde < a.hasta;
}

function turnosDe(asistenteId: string, turnos: Turno[]): Turno[] {
  return turnos.filter(
    (t) => t.asistente === asistenteId && VIGENTES.has(t.estado) && t.dia >= 0 && t.dia <= 6,
  );
}

export function horasSemana(asistenteId: string, turnos: Turno[]): number {
  return turnosDe(asistenteId, turnos).reduce((s, t) => s + (t.hasta - t.desde), 0);
}

export function disponibleEn(asistente: Asistente, franja: Franja): boolean {
  return asistente.disponibilidad.some(
    ([dia, desde, hasta]) => dia === franja.dia && desde <= franja.desde && franja.hasta <= hasta,
  );
}

// CU-01 Asignar turno ------------------------------------------------------

export interface Verificacion {
  clave: string;
  ok: boolean;
  advertencia?: boolean;
  titulo: string;
  detalle: string;
  progreso?: { usado: number; nuevo: number; tope: number };
}

export function verificarAsignacion(
  asistente: Asistente,
  franja: Franja,
  turnos: Turno[],
  acepta: boolean,
): Verificacion[] {
  const duracion = Math.max(0, franja.hasta - franja.desde);
  const choque = turnosDe(asistente.id, turnos).find((t) => seTraslapan(t, franja));
  const actuales = horasSemana(asistente.id, turnos);
  const total = actuales + duracion;
  const disponible = disponibleEn(asistente, franja);
  const valida = franja.hasta > franja.desde;

  return [
    {
      clave: "activo",
      ok: asistente.activo,
      titulo: "Asistente activo",
      detalle: asistente.activo ? "Puede recibir turnos" : "Renunció o fue dado de baja",
    },
    {
      clave: "franja",
      ok: valida,
      titulo: "Franja válida",
      detalle: valida ? `${hora(franja.desde)} a ${hora(franja.hasta)}` : "El fin debe ser posterior al inicio",
    },
    {
      clave: "traslape",
      ok: !choque,
      titulo: "Sin traslapes",
      detalle: choque
        ? `Choca con su turno en ${buscarLaboratorio(choque.lab).nombre} (${buscarLaboratorio(choque.lab).campus}), ${hora(choque.desde)} a ${hora(choque.hasta)}`
        : "Revisado en los cuatro laboratorios",
    },
    {
      clave: "tope",
      ok: total <= asistente.tope,
      titulo: "Tope semanal de Becas",
      detalle: `${horasTexto(actuales)} + ${horasTexto(duracion)} = ${horasTexto(total)} de ${horasTexto(asistente.tope)}`,
      progreso: { usado: actuales, nuevo: total, tope: asistente.tope },
    },
    {
      clave: "disponibilidad",
      ok: disponible || acepta,
      advertencia: !disponible,
      titulo: "Disponibilidad declarada",
      detalle: disponible
        ? "El bloque está en su postulación"
        : acepta
          ? "Fuera de su postulación, pero el asistente lo aceptó"
          : "No lo declaró en su postulación. Solo se asigna si el asistente lo acepta.",
    },
  ];
}

// CU-02 Reservar máquina ---------------------------------------------------

export const DURACION_MAXIMA = 2;
export const CUOTA_SEMANAL = 6;

export function laboratorioAbierto(labId: string, franja: Franja, turnos: Turno[]) {
  const cubren = turnos
    .filter((t) => t.lab === labId && t.dia === franja.dia && VIGENTES.has(t.estado))
    .sort((a, b) => a.desde - b.desde);
  let cursor = franja.desde;
  for (const t of cubren) {
    if (t.desde <= cursor && cursor < t.hasta) cursor = t.hasta;
  }
  return { abierto: cursor >= franja.hasta, turnos: cubren };
}

export type EstadoMaquina = "libre" | "ocupada" | "danada";

export function estadoMaquina(
  labId: string,
  numero: number,
  franja: Franja,
  reservas: Reserva[],
): EstadoMaquina {
  if ((MAQUINAS_FUERA_DE_SERVICIO[labId] ?? []).includes(numero)) return "danada";
  const ocupada = reservas.some(
    (r) => r.lab === labId && r.maquina === numero && seTraslapan(r, franja),
  );
  return ocupada ? "ocupada" : "libre";
}

// CU-03 Cerrar mes ---------------------------------------------------------
// Replica CalculadoraDePago: horas reales, recargo nocturno o de fin de
// semana y horas sobre el tope semanal registradas sin pago.

export interface LineaPago {
  asistente: Asistente;
  base: number;
  recargo: number;
  sinPago: number;
  monto: number;
}

function lunesDe(fecha: string): string {
  const d = new Date(`${fecha}T00:00:00Z`);
  const dia = (d.getUTCDay() + 6) % 7;
  d.setUTCDate(d.getUTCDate() - dia);
  return d.toISOString().slice(0, 10);
}

export function calcularCierre(): LineaPago[] {
  const porAsistente = new Map<string, { fecha: string; inicio: number; horas: number }[]>();
  for (const [id, fecha, inicio, entrada, salida] of MARCAS_NOVIEMBRE) {
    const lista = porAsistente.get(id) ?? [];
    lista.push({ fecha, inicio, horas: salida - entrada });
    porAsistente.set(id, lista);
  }

  const lineas: LineaPago[] = [];
  for (const [id, marcas] of porAsistente) {
    const asistente = buscarAsistente(id);
    const acumulado = new Map<string, number>();
    let base = 0, recargo = 0, sinPago = 0, monto = 0;
    marcas.sort((x, y) => x.fecha.localeCompare(y.fecha) || x.inicio - y.inicio);
    for (const m of marcas) {
      const semana = lunesDe(m.fecha);
      const previo = acumulado.get(semana) ?? 0;
      const pagables = Math.min(m.horas, Math.max(0, asistente.tope - previo));
      acumulado.set(semana, previo + m.horas);
      sinPago += m.horas - pagables;
      const diaSemana = new Date(`${m.fecha}T00:00:00Z`).getUTCDay();
      const conRecargo = m.inicio >= 18 || diaSemana === 0 || diaSemana === 6;
      const tarifa = TARIFARIO[asistente.categoria];
      if (conRecargo) {
        recargo += pagables;
        monto += pagables * tarifa * (1 + TARIFARIO.recargo / 100);
      } else {
        base += pagables;
        monto += pagables * tarifa;
      }
    }
    lineas.push({ asistente, base, recargo, sinPago, monto: Math.round(monto * 100) / 100 });
  }
  return lineas.sort((x, y) => x.asistente.carne.localeCompare(y.asistente.carne));
}

export function archivoBecas(lineas: LineaPago[]): string {
  const encabezado = "periodo;carne;nombre;categoria;horas_base;horas_recargo;horas_no_pagadas;monto";
  const filas = lineas.map((l) =>
    [
      "2026-11",
      l.asistente.carne,
      l.asistente.nombre,
      l.asistente.categoria,
      l.base.toFixed(2),
      l.recargo.toFixed(2),
      l.sinPago.toFixed(2),
      l.monto.toFixed(2),
    ].join(";"),
  );
  return [encabezado, ...filas].join("\n") + "\n";
}
