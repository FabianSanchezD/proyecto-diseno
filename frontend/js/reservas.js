// CU-02 Reservar máquina: flujo en tres pasos pensado para el celular.

(() => {
  const $ = (id) => document.getElementById(id);
  const estudiante = { ...DATOS.estudiante, activa: null };
  const reservas = DATOS.reservas.map((r) => ({ ...r }));
  const estado = { lab: "L1", dia: 2, maquina: null };
  const diasDisponibles = [2, 3, 4, 5]; // hoy miércoles en la demo

  $("nombre").textContent = estudiante.nombre;

  function franja() {
    const desde = Number($("inicio").value);
    return { dia: estado.dia, desde, hasta: desde + Number($("duracion").value) };
  }

  function chips(contenedor, opciones, seleccionado, alElegir) {
    contenedor.innerHTML = "";
    opciones.forEach(({ valor, texto }) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "chip";
      b.textContent = texto;
      b.setAttribute("aria-pressed", String(valor === seleccionado));
      b.addEventListener("click", () => alElegir(valor));
      contenedor.append(b);
    });
  }

  function dibujarCuota() {
    const usado = estudiante.horasSemana;
    $("cuota-texto").textContent = `Llevás ${UI.horasTexto(usado)} reservadas de ${REGLAS.CUOTA_SEMANAL} h esta semana.`;
    $("cuota-barra").setAttribute("aria-valuenow", String(usado));
    $("cuota-barra").firstElementChild.style.width = `${(usado / REGLAS.CUOTA_SEMANAL) * 100}%`;
    const caja = $("reserva-activa");
    if (estudiante.activa) {
      const r = estudiante.activa;
      caja.hidden = false;
      caja.innerHTML = `<p><strong>Reserva activa:</strong> máquina ${String(r.maquina).padStart(2, "0")}, ${DATOS.dias[r.dia]} ${UI.hora(r.desde)} a ${UI.hora(r.hasta)}. Para hacer otra, cancelá esta primero.</p>`;
    } else {
      caja.hidden = true;
    }
  }

  // Valida en el mismo orden que PoliticaDeReservas y explica en lenguaje simple.
  function problema(f) {
    const lab = REGLAS.laboratorioAbierto(estado.lab, f, DATOS.turnos);
    if (f.hasta - f.desde > REGLAS.DURACION_MAXIMA) return "Una reserva no puede pasar de 2 horas.";
    if (!lab.abierto) return "El laboratorio estará cerrado en parte de esa franja: no hay asistente de turno.";
    if (estudiante.activa) return "Ya tenés una reserva activa. Solo se permite una a la vez.";
    if (estudiante.horasSemana + (f.hasta - f.desde) > REGLAS.CUOTA_SEMANAL) {
      const restan = REGLAS.CUOTA_SEMANAL - estudiante.horasSemana;
      return `Te quedan ${UI.horasTexto(restan)} esta semana. Elegí una duración menor.`;
    }
    return null;
  }

  function dibujarEstadoLab(f) {
    const { abierto, turnos } = REGLAS.laboratorioAbierto(estado.lab, f, DATOS.turnos);
    const caja = $("estado-lab");
    if (abierto) {
      caja.className = "aviso aviso--exito";
      caja.innerHTML = `<p><strong>Abierto</strong> de ${UI.hora(f.desde)} a ${UI.hora(f.hasta)}.</p>`;
    } else {
      const horario = turnos.length
        ? turnos.map((t) => `${UI.hora(t.desde)} a ${UI.hora(t.hasta)}`).join(", ")
        : "sin turnos ese día";
      caja.className = "aviso aviso--alerta";
      caja.innerHTML = `<p><strong>Cerrado en esa franja.</strong> Horario abierto ese día: ${horario}.</p>`;
    }
  }

  function dibujarMaquinas(f, hayProblema) {
    const lab = UI.laboratorio(estado.lab);
    const contenedor = $("maquinas");
    contenedor.innerHTML = "";
    let libres = 0;
    for (let n = 1; n <= lab.maquinas; n++) {
      const situacion = REGLAS.estadoMaquina(estado.lab, n, f, reservas);
      if (situacion === "libre") libres++;
      const b = document.createElement("button");
      b.type = "button";
      b.className = `maquina maquina--${situacion}`;
      const etiqueta = { libre: "Libre", ocupada: "Ocupada", danada: "Dañada" }[situacion];
      b.innerHTML = `${String(n).padStart(2, "0")}<small>${etiqueta}</small>`;
      b.setAttribute("aria-label", `Máquina ${n}: ${etiqueta}`);
      b.disabled = situacion !== "libre" || hayProblema;
      b.setAttribute("aria-pressed", String(estado.maquina === n));
      b.addEventListener("click", () => { estado.maquina = n; dibujar(); });
      contenedor.append(b);
    }
    $("resumen-maquinas").textContent = `${libres} de ${lab.maquinas} libres en esa franja.`;
    if (estado.maquina && REGLAS.estadoMaquina(estado.lab, estado.maquina, f, reservas) !== "libre") {
      estado.maquina = null;
    }
  }

  function dibujar() {
    chips($("labs"), DATOS.laboratorios.map((l) => ({ valor: l.id, texto: `${l.nombre.replace("Laboratorio", "Lab")}, ${l.campus}` })), estado.lab, (v) => {
      estado.lab = v; estado.maquina = null; dibujar();
    });
    chips($("dias"), diasDisponibles.map((d) => ({ valor: d, texto: d === 2 ? "Hoy" : DATOS.diasCortos[d] })), estado.dia, (v) => {
      estado.dia = v; estado.maquina = null; dibujar();
    });
    const f = franja();
    const error = problema(f);
    dibujarCuota();
    dibujarEstadoLab(f);
    dibujarMaquinas(f, Boolean(error));
    $("error").hidden = !error;
    $("error").textContent = error || "";
    $("confirmar").disabled = Boolean(error) || !estado.maquina;
    $("confirmar").textContent = estado.maquina
      ? `Reservar máquina ${String(estado.maquina).padStart(2, "0")}, ${UI.hora(f.desde)} a ${UI.hora(f.hasta)}`
      : "Elegí una máquina";
  }

  $("confirmar").addEventListener("click", () => {
    const f = franja();
    const reserva = { lab: estado.lab, maquina: estado.maquina, ...f, estudiante: estudiante.id };
    reservas.push(reserva);
    estudiante.activa = reserva;
    estudiante.horasSemana += f.hasta - f.desde;
    $("detalle-confirmacion").textContent = `${UI.laboratorio(estado.lab).nombre}, máquina ${String(estado.maquina).padStart(2, "0")}. ${DATOS.dias[f.dia]} de ${UI.hora(f.desde)} a ${UI.hora(f.hasta)}. Te enviamos la confirmación por correo.`;
    $("plazo").innerHTML = `Llegá antes de las <strong>${UI.hora(f.desde + 0.25)}</strong>. Si no, la reserva se libera sola y la máquina queda para quien llegue.`;
    $("formulario").hidden = true;
    $("confirmacion").hidden = false;
    $("confirmacion").focus();
    dibujarCuota();
  });

  $("cancelar").addEventListener("click", () => {
    const r = estudiante.activa;
    reservas.splice(reservas.indexOf(r), 1);
    estudiante.horasSemana -= r.hasta - r.desde;
    estudiante.activa = null;
    estado.maquina = null;
    $("confirmacion").hidden = true;
    $("formulario").hidden = false;
    dibujar();
    UI.toast("Reserva cancelada. La máquina quedó libre.");
  });

  $("otra").addEventListener("click", () => {
    estado.maquina = null;
    $("confirmacion").hidden = true;
    $("formulario").hidden = false;
    dibujar();
  });

  UI.opcionesDeHora($("inicio"), 7, 21.5);
  $("inicio").value = "9";
  $("inicio").addEventListener("change", dibujar);
  $("duracion").addEventListener("change", dibujar);
  dibujar();
})();
