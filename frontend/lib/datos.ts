// Datos de demostración. El front end no se conecta a la base de datos:
// estos datos imitan lo que devolvería la API.
// Las horas se expresan en horas decimales (8.5 = 8:30). Día 0 = lunes.

export type Categoria = "A" | "B";
export type EstadoTurno = "asignado" | "vacante" | "no_cubierto";

export interface Laboratorio {
  id: string;
  nombre: string;
  campus: string;
  maquinas: number;
}

export interface Usuario {
  id: string;
  nombre: string;
  rol: string;
  laboratorio: string | null;
}

/** [día, desde, hasta] */
export type Bloque = [number, number, number];

export interface Asistente {
  id: string;
  nombre: string;
  carne: string;
  categoria: Categoria;
  tope: number;
  activo: boolean;
  disponibilidad: Bloque[];
}

export interface Franja {
  dia: number;
  desde: number;
  hasta: number;
}

export interface Turno extends Franja {
  id: string;
  lab: string;
  asistente: string | null;
  estado: EstadoTurno;
}

export interface Reserva extends Franja {
  lab: string;
  maquina: number;
  estudiante: string;
}

/** [asistente, fecha, inicio programado, entrada, salida] */
export type MarcaMes = [string, string, number, number, number];

export const SEMANA = {
  lunes: "2026-12-07",
  etiqueta: "Semana del 7 al 13 de diciembre de 2026",
};

export const DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"];
export const DIAS_CORTOS = ["Lun 7", "Mar 8", "Mié 9", "Jue 10", "Vie 11", "Sáb 12", "Dom 13"];

export const LABORATORIOS: Laboratorio[] = [
  { id: "L1", nombre: "Laboratorio 1", campus: "Cartago", maquinas: 24 },
  { id: "L2", nombre: "Laboratorio 2", campus: "Cartago", maquinas: 18 },
  { id: "L3", nombre: "Laboratorio 3", campus: "San José", maquinas: 20 },
  { id: "L4", nombre: "Laboratorio 4", campus: "San José", maquinas: 16 },
];

export const USUARIOS: Usuario[] = [
  { id: "coord1", nombre: "Laura Mena", rol: "Coordinadora del Laboratorio 1", laboratorio: "L1" },
  { id: "sop", nombre: "Jorge Solís", rol: "Coordinador de Soporte", laboratorio: null },
];

export const ASISTENTES: Asistente[] = [
  { id: "ana", nombre: "Ana Rojas", carne: "2023101", categoria: "A", tope: 12, activo: true,
    disponibilidad: [[0, 7, 13], [1, 7, 13], [2, 7, 18], [3, 7, 13], [4, 7, 13]] },
  { id: "beto", nombre: "Alberto Vargas", carne: "2022344", categoria: "B", tope: 20, activo: true,
    disponibilidad: [[0, 12, 22], [1, 12, 22], [2, 12, 22], [3, 12, 22], [4, 12, 22], [5, 8, 14]] },
  { id: "carla", nombre: "Carla Jiménez", carne: "2024017", categoria: "A", tope: 8, activo: true,
    disponibilidad: [[0, 7, 22], [2, 7, 22], [4, 7, 22]] },
  { id: "diego", nombre: "Diego Araya", carne: "2023555", categoria: "B", tope: 15, activo: true,
    disponibilidad: [[1, 7, 22], [3, 7, 22], [5, 7, 18], [6, 8, 14]] },
  { id: "eva", nombre: "Eva Castro", carne: "2021888", categoria: "A", tope: 10, activo: false,
    disponibilidad: [[0, 7, 22]] },
];

export const TURNOS: Turno[] = [
  { id: "t1", lab: "L1", asistente: "ana", dia: 0, desde: 7, hasta: 12, estado: "asignado" },
  { id: "t2", lab: "L1", asistente: "beto", dia: 0, desde: 12, hasta: 17, estado: "asignado" },
  { id: "t3", lab: "L1", asistente: "carla", dia: 0, desde: 17, hasta: 21, estado: "asignado" },
  { id: "t4", lab: "L1", asistente: "diego", dia: 1, desde: 7, hasta: 12, estado: "asignado" },
  { id: "t5", lab: "L1", asistente: "beto", dia: 1, desde: 12, hasta: 17, estado: "asignado" },
  { id: "t6", lab: "L1", asistente: "ana", dia: 2, desde: 7, hasta: 11, estado: "asignado" },
  { id: "t7", lab: "L1", asistente: null, dia: 2, desde: 11, hasta: 15, estado: "vacante" },
  { id: "t8", lab: "L1", asistente: "diego", dia: 3, desde: 7, hasta: 12, estado: "asignado" },
  { id: "t9", lab: "L1", asistente: "carla", dia: 4, desde: 7, hasta: 11, estado: "asignado" },
  { id: "t10", lab: "L1", asistente: "beto", dia: 5, desde: 8, hasta: 12, estado: "asignado" },
  // Turnos de otros laboratorios: cuentan para traslape y tope.
  { id: "t11", lab: "L3", asistente: "ana", dia: 3, desde: 8, hasta: 11, estado: "asignado" },
  { id: "t12", lab: "L2", asistente: "diego", dia: 5, desde: 9, hasta: 13, estado: "asignado" },
  { id: "t13", lab: "L2", asistente: "carla", dia: 2, desde: 14, hasta: 18, estado: "asignado" },
  // Semana pasada: terminó sin marca de entrada.
  { id: "t0", lab: "L1", asistente: "beto", dia: -3, desde: 17, hasta: 21, estado: "no_cubierto" },
];

export const MAQUINAS_FUERA_DE_SERVICIO: Record<string, number[]> = {
  L1: [5, 17],
  L2: [3],
  L3: [],
  L4: [8, 9],
};

export const RESERVAS: Reserva[] = [
  { lab: "L1", maquina: 1, dia: 2, desde: 8, hasta: 10, estudiante: "otro" },
  { lab: "L1", maquina: 2, dia: 2, desde: 9, hasta: 11, estudiante: "otro" },
  { lab: "L1", maquina: 3, dia: 2, desde: 9, hasta: 10.5, estudiante: "otro" },
  { lab: "L1", maquina: 8, dia: 2, desde: 10, hasta: 12, estudiante: "otro" },
  { lab: "L1", maquina: 12, dia: 3, desde: 8, hasta: 9, estudiante: "otro" },
];

export const ESTUDIANTE = { id: "maria", nombre: "María", horasSemana: 2.5 };

/** Momento de referencia de la demo: miércoles 9 de diciembre, 10:20. */
export const AHORA = { dia: 2, hora: 10 + 20 / 60 };

export const TARIFARIO = { vigenteDesde: "2026-07-01", A: 2000, B: 2500, recargo: 50 };

export const MARCAS_NOVIEMBRE: MarcaMes[] = [
  ["ana", "2026-11-02", 7, 7.1, 12], ["ana", "2026-11-04", 7, 7, 11],
  ["ana", "2026-11-05", 18, 18, 21], ["ana", "2026-11-09", 7, 7, 12],
  ["ana", "2026-11-11", 7, 7, 11], ["ana", "2026-11-16", 7, 7, 12],
  ["ana", "2026-11-18", 7, 7, 11], ["ana", "2026-11-23", 7, 7, 12],
  ["beto", "2026-11-02", 12, 12, 17], ["beto", "2026-11-03", 12, 12, 17],
  ["beto", "2026-11-07", 8, 8, 12], ["beto", "2026-11-10", 12, 12, 17],
  ["beto", "2026-11-14", 8, 8, 12], ["beto", "2026-11-17", 12, 12, 17],
  ["beto", "2026-11-24", 12, 12, 17],
  ["carla", "2026-11-02", 17, 17, 21], ["carla", "2026-11-04", 14, 14, 18],
  ["carla", "2026-11-06", 7, 7, 11], ["carla", "2026-11-09", 17, 17, 21],
  ["carla", "2026-11-13", 7, 7, 11], ["carla", "2026-11-20", 7, 7, 10.5],
  ["diego", "2026-11-03", 7, 7, 12], ["diego", "2026-11-05", 7, 7, 12],
  ["diego", "2026-11-07", 9, 9, 13], ["diego", "2026-11-08", 9, 9, 13],
  ["diego", "2026-11-17", 7, 7, 12], ["diego", "2026-11-19", 7, 7.25, 12],
];

export const INCIDENCIAS_NOVIEMBRE = [
  { asistente: "carla", texto: "Turno del 27/11: marcó entrada sin salida. No se paga; revisar por fuera." },
];
