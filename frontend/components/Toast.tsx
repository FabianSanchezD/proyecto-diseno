"use client";

import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";

interface Accion {
  texto: string;
  alHacer: () => void;
}

interface Mensaje {
  id: number;
  texto: string;
  accion?: Accion;
}

const ContextoToast = createContext<(texto: string, accion?: Accion) => void>(() => {});

export function useToast() {
  return useContext(ContextoToast);
}

export function ProveedorToast({ children }: { children: ReactNode }) {
  const [mensaje, setMensaje] = useState<Mensaje | null>(null);
  const contador = useRef(0);

  const mostrar = useCallback((texto: string, accion?: Accion) => {
    contador.current += 1;
    setMensaje({ id: contador.current, texto, accion });
  }, []);

  useEffect(() => {
    if (!mensaje) return;
    const temporizador = setTimeout(() => setMensaje(null), 6000);
    return () => clearTimeout(temporizador);
  }, [mensaje]);

  return (
    <ContextoToast.Provider value={mostrar}>
      {children}
      <div role="status" aria-live="polite" className="fixed bottom-6 left-1/2 z-20 -translate-x-1/2">
        {mensaje && (
          <div className="flex max-w-[calc(100vw-32px)] items-center gap-4 rounded-lg bg-texto px-4 py-3 text-white shadow-tarjeta">
            <span>{mensaje.texto}</span>
            {mensaje.accion && (
              <button
                type="button"
                className="font-semibold text-sky-300"
                onClick={() => {
                  mensaje.accion?.alHacer();
                  setMensaje(null);
                }}
              >
                {mensaje.accion.texto}
              </button>
            )}
          </div>
        )}
      </div>
    </ContextoToast.Provider>
  );
}
