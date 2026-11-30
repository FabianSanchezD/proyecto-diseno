import type { Metadata } from "next";
import { Geist } from "next/font/google";
import { Navegacion } from "@/components/Navegacion";
import { ProveedorToast } from "@/components/Toast";
import "./globals.css";

const geist = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: { default: "CompuLab", template: "%s | CompuLab" },
  description: "Administración de los laboratorios de cómputo de la Escuela de Computación",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="es" className={`${geist.variable} antialiased`}>
      <body className="min-h-screen bg-fondo font-sans text-texto">
        <a
          href="#contenido"
          className="absolute -left-[999px] z-10 bg-white p-2 focus:left-4 focus:top-2"
        >
          Saltar al contenido
        </a>
        <ProveedorToast>
          <Navegacion />
          <main id="contenido" className="mx-auto max-w-6xl px-4 pt-6 pb-16">
            {children}
          </main>
        </ProveedorToast>
      </body>
    </html>
  );
}
