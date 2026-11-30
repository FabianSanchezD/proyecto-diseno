"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cx } from "./ui";

const ENLACES = [
  { href: "/", texto: "Panel" },
  { href: "/horario", texto: "Horario" },
  { href: "/reservas", texto: "Reservar máquina" },
  { href: "/cierre", texto: "Cierre de mes" },
];

export function Navegacion() {
  const ruta = usePathname();
  return (
    <header className="bg-primario text-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3">
        <Link href="/" className="text-lg font-bold text-white no-underline">
          CompuLab <span className="font-normal opacity-85">Escuela de Computación</span>
        </Link>
        <nav aria-label="Principal" className="flex flex-wrap gap-1">
          {ENLACES.map(({ href, texto }) => {
            const actual = ruta === href;
            return (
              <Link
                key={href}
                href={href}
                aria-current={actual ? "page" : undefined}
                className={cx(
                  "rounded-lg px-3 py-2 text-white no-underline hover:bg-white/15",
                  actual ? "bg-white/20 font-semibold" : "opacity-90",
                )}
              >
                {texto}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
