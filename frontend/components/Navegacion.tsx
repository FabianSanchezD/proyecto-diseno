"use client";

import Image from "next/image";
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
      <div className="mx-auto flex max-w-6xl flex-col items-center gap-3 px-4 py-3">
        <Link
          href="/"
          className="flex flex-wrap items-center justify-center gap-x-4 gap-y-2 text-lg font-bold text-white no-underline"
        >
          <Image
            src="/logo-tec.png"
            alt="TEC, Tecnológico de Costa Rica"
            width={580}
            height={110}
            priority
            className="h-8 w-auto brightness-0 invert"
          />
          <span aria-hidden="true" className="hidden h-7 w-px bg-white/40 sm:block" />
          <span>
            CompuLab <span className="font-normal opacity-85">Escuela de Computación</span>
          </span>
        </Link>
        <nav aria-label="Principal" className="flex flex-wrap justify-center gap-1">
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
