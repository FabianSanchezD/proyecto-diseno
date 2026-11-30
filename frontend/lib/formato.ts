import { ASISTENTES, LABORATORIOS, type Asistente, type Laboratorio } from "./datos";

const formatoMoneda = new Intl.NumberFormat("es-CR", {
  style: "currency",
  currency: "CRC",
  maximumFractionDigits: 2,
});

export function hora(h: number): string {
  const horas = Math.floor(h);
  const minutos = Math.round((h - horas) * 60);
  return `${horas}:${String(minutos).padStart(2, "0")}`;
}

export function horasTexto(h: number): string {
  const redondeado = Math.round(h * 100) / 100;
  return `${String(redondeado).replace(".", ",")} h`;
}

export function moneda(monto: number): string {
  return formatoMoneda.format(monto);
}

export function numeroMaquina(n: number): string {
  return String(n).padStart(2, "0");
}

export function opcionesDeHora(desde: number, hasta: number, paso = 0.5): number[] {
  const opciones: number[] = [];
  for (let h = desde; h <= hasta; h += paso) opciones.push(h);
  return opciones;
}

export function buscarAsistente(id: string): Asistente {
  const asistente = ASISTENTES.find((a) => a.id === id);
  if (!asistente) throw new Error(`asistente ${id} desconocido`);
  return asistente;
}

export function buscarLaboratorio(id: string): Laboratorio {
  const lab = LABORATORIOS.find((l) => l.id === id);
  if (!lab) throw new Error(`laboratorio ${id} desconocido`);
  return lab;
}
