"use client";

import { useRef, useState } from "react";
import { useToast } from "@/components/Toast";
import { Aviso, boton, cx } from "@/components/ui";

export function MarcarEntrada() {
  const dialogo = useRef<HTMLDialogElement>(null);
  const [horaMarca, setHoraMarca] = useState("");
  const toast = useToast();

  return (
    <>
      <button
        type="button"
        className={cx(boton.base, boton.secundario)}
        onClick={() => {
          setHoraMarca(new Date().toLocaleTimeString("es-CR", { hour: "2-digit", minute: "2-digit" }));
          dialogo.current?.showModal();
        }}
      >
        Marcar entrada (asistente en la puerta)
      </button>

      <dialog
        ref={dialogo}
        aria-labelledby="titulo-marca"
        className="m-auto w-[calc(100%-32px)] max-w-md rounded-xl p-6 shadow-2xl"
      >
        <h2 id="titulo-marca" className="mb-2 text-lg font-semibold">Marcar entrada</h2>
        <p className="mb-3">Ana Rojas, Laboratorio 1. Turno de 7:00 a 11:00.</p>
        <Aviso tono="info">
          Se registra la hora real: <strong>{horaMarca}</strong>. Es la que cuenta para el pago.
        </Aviso>
        <div className="mt-5 flex flex-wrap justify-end gap-2">
          <button type="button" className={cx(boton.base, boton.secundario)} onClick={() => dialogo.current?.close()}>
            Cancelar
          </button>
          <button
            type="button"
            className={cx(boton.base, boton.primario)}
            onClick={() => {
              dialogo.current?.close();
              toast("Entrada marcada. El laboratorio queda abierto.");
            }}
          >
            Marcar entrada
          </button>
        </div>
      </dialog>
    </>
  );
}
