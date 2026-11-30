import { Horario } from "@/components/horario/Horario";
import { Encabezado } from "@/components/ui";
import { SEMANA } from "@/lib/datos";

export const metadata = { title: "Horario" };

export default function PaginaHorario() {
  return (
    <>
      <Encabezado titulo="Horario del laboratorio" subtitulo={SEMANA.etiqueta} />
      <Horario />
    </>
  );
}
