// Utilidades compartidas por todas las pantallas.

window.UI = (() => {
  const formatoMoneda = new Intl.NumberFormat("es-CR", {
    style: "currency",
    currency: "CRC",
    maximumFractionDigits: 2,
  });

  function hora(h) {
    const horas = Math.floor(h);
    const minutos = Math.round((h - horas) * 60);
    return `${horas}:${String(minutos).padStart(2, "0")}`;
  }

  function horasTexto(h) {
    const redondeado = Math.round(h * 100) / 100;
    return `${String(redondeado).replace(".", ",")} h`;
  }

  function moneda(monto) {
    return formatoMoneda.format(monto);
  }

  function asistente(id) {
    return DATOS.asistentes.find((a) => a.id === id);
  }

  function laboratorio(id) {
    return DATOS.laboratorios.find((l) => l.id === id);
  }

  let temporizador = null;
  function toast(mensaje, accion) {
    let caja = document.querySelector(".toast");
    if (!caja) {
      caja = document.createElement("div");
      caja.className = "toast";
      caja.setAttribute("role", "status");
      caja.setAttribute("aria-live", "polite");
      document.body.append(caja);
    }
    caja.innerHTML = "";
    const texto = document.createElement("span");
    texto.textContent = mensaje;
    caja.append(texto);
    if (accion) {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.textContent = accion.texto;
      boton.addEventListener("click", () => {
        accion.alHacer();
        caja.hidden = true;
      });
      caja.append(boton);
    }
    caja.hidden = false;
    clearTimeout(temporizador);
    temporizador = setTimeout(() => (caja.hidden = true), 6000);
  }

  function opcionesDeHora(select, desde, hasta, paso = 0.5) {
    select.innerHTML = "";
    for (let h = desde; h <= hasta; h += paso) {
      const opcion = document.createElement("option");
      opcion.value = String(h);
      opcion.textContent = hora(h);
      select.append(opcion);
    }
  }

  return { hora, horasTexto, moneda, asistente, laboratorio, toast, opcionesDeHora };
})();
