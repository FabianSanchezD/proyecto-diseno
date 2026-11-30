import Link from "next/link";
import { MarcarEntrada } from "@/components/panel/MarcarEntrada";
import { Encabezado, Insignia, Tarjeta, boton, cx } from "@/components/ui";
import { AHORA, LABORATORIOS, MAQUINAS_FUERA_DE_SERVICIO, TURNOS } from "@/lib/datos";
import { buscarAsistente, hora } from "@/lib/formato";

export const metadata = { title: "Panel | CompuLab" };

export default function Panel() {
  const sinResponsable = TURNOS.filter((t) => t.estado === "vacante").length;
  const danadas = Object.values(MAQUINAS_FUERA_DE_SERVICIO).flat().length;

  return (
    <div className="space-y-6">
      <Encabezado
        titulo="Panel de Soporte"
        subtitulo="Miércoles 9 de diciembre de 2026, 10:20. Lo que requiere atención aparece primero."
      />

      <section aria-labelledby="titulo-ahora">
        <h2 id="titulo-ahora" className="mb-3 text-lg font-semibold">Ahora mismo</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {LABORATORIOS.map((lab) => {
            const turno = TURNOS.find(
              (t) => t.lab === lab.id && t.dia === AHORA.dia && t.desde <= AHORA.hora && AHORA.hora < t.hasta,
            );
            const abierto = turno?.estado === "asignado" && turno.asistente !== null;
            const fuera = MAQUINAS_FUERA_DE_SERVICIO[lab.id]?.length ?? 0;
            return (
              <Tarjeta key={lab.id}>
                <h3 className="font-semibold">{lab.nombre}</h3>
                <p className="mb-2 text-sm text-texto-suave">{lab.campus}</p>
                <Insignia tono={abierto ? "exito" : "error"}>{abierto ? "Abierto" : "Cerrado"}</Insignia>
                <p className="mt-2">
                  {abierto && turno?.asistente
                    ? `Turno de ${buscarAsistente(turno.asistente).nombre.split(" ")[0]} hasta las ${hora(turno.hasta)}`
                    : "No hay asistente de turno"}
                </p>
                <p className="mt-1 text-sm text-texto-suave">
                  {lab.maquinas - fuera} de {lab.maquinas} máquinas en servicio
                </p>
              </Tarjeta>
            );
          })}
        </div>
      </section>

      <section aria-label="Pendientes" className="grid gap-4 md:grid-cols-2">
        <Tarjeta>
          <p className="text-3xl font-bold">{sinResponsable}</p>
          <p className="text-texto-suave">Turnos de esta semana sin responsable</p>
          <Link href="/horario" className="text-primario underline">Reasignar en el horario</Link>
        </Tarjeta>
        <Tarjeta>
          <p className="text-3xl font-bold">{danadas}</p>
          <p className="text-texto-suave">Máquinas fuera de servicio en los cuatro laboratorios</p>
        </Tarjeta>
      </section>

      <Tarjeta aria-labelledby="titulo-tareas">
        <h2 id="titulo-tareas" className="mb-3 text-lg font-semibold">¿Qué necesita hacer?</h2>
        <div className="grid gap-3 md:grid-cols-2">
          <Link className={cx(boton.base, boton.secundario)} href="/horario">Armar el horario y asignar turnos</Link>
          <Link className={cx(boton.base, boton.secundario)} href="/reservas">Reservar una máquina (estudiantes)</Link>
          <Link className={cx(boton.base, boton.secundario)} href="/cierre">Cerrar el mes y generar el archivo para Becas</Link>
          <MarcarEntrada />
        </div>
      </Tarjeta>
    </div>
  );
}
