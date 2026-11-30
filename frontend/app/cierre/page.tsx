import { Cierre } from "@/components/cierre/Cierre";
import { Encabezado } from "@/components/ui";

export const metadata = { title: "Cierre de mes" };

export default function PaginaCierre() {
  return (
    <>
      <Encabezado
        titulo="Cierre de mes"
        subtitulo="Consolida las horas reales de cada asistente según sus marcas y calcula el pago para Becas."
      />
      <Cierre />
    </>
  );
}
