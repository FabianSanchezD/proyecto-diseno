// CU-01 Asignar turno: rejilla semanal y formulario con verificación en vivo.

(() => {
  const HORA_INICIO = 7;
  const HORA_FIN = 22;
  const turnos = DATOS.turnos.map((t) => ({ ...t }));
  let siguienteId = 100;
  let ultimoAsignado = null;

  const $ = (id) => document.getElementById(id);
  const usuarioSel = $("usuario");
  const labSel = $("laboratorio");
  const asistenteSel = $("asistente");
  const diaSel = $("dia");
  const desdeSel = $("desde");
  const hastaSel = $("hasta");
  const acepta = $("acepta");

  $("etiqueta-semana").textContent = DATOS.semana.etiqueta;

  function usuarioActual() {
    return DATOS.usuarios.find((u) => u.id === usuarioSel.value);
  }

  // Permisos: el coordinador de laboratorio solo ve y modifica el suyo.
  function cargarLaboratorios() {
    const usuario = usuarioActual();
    const visibles = usuario.laboratorio
      ? DATOS.laboratorios.filter((l) => l.id === usuario.laboratorio)
      : DATOS.laboratorios;
    labSel.innerHTML = visibles
      .map((l) => `<option value="${l.id}">${l.nombre} (${l.campus})</option>`)
      .join("");
    labSel.disabled = visibles.length === 1;
    $("ayuda-permiso").textContent = usuario.laboratorio
      ? "Solo puede armar el horario de su laboratorio."
      : "Como coordinador de Soporte puede ver y modificar todos.";
  }

  function cargarFormulario() {
    asistenteSel.innerHTML = DATOS.asistentes
      .map((a) => {
        const horas = REGLAS.horasSemana(a.id, turnos);
        const sufijo = a.activo ? `${UI.horasTexto(horas)} de ${UI.horasTexto(a.tope)}` : "inactivo";
        return `<option value="${a.id}">${a.nombre} (cat. ${a.categoria}), ${sufijo}</option>`;
      })
      .join("");
    diaSel.innerHTML = DATOS.dias.map((d, i) => `<option value="${i}">${d} ${DATOS.diasCortos[i].split(" ")[1]}</option>`).join("");
    UI.opcionesDeHora(desdeSel, HORA_INICIO, HORA_FIN - 0.5);
    UI.opcionesDeHora(hastaSel, HORA_INICIO + 0.5, HORA_FIN);
    asistenteSel.value = "beto";
    desdeSel.value = "13";
    hastaSel.value = "17";
    diaSel.value = "2";
  }

  function franjaPropuesta() {
    return { dia: Number(diaSel.value), desde: Number(desdeSel.value), hasta: Number(hastaSel.value) };
  }

  function bloqueTurno(t, clase, texto) {
    const div = document.createElement("div");
    div.className = `turno ${clase}`;
    div.style.top = `calc(${t.desde - HORA_INICIO} * var(--hora-alto))`;
    div.style.height = `calc(${t.hasta - t.desde} * var(--hora-alto) - 2px)`;
    div.innerHTML = texto;
    return div;
  }

  function dibujarSemana(verificaciones) {
    const semana = $("semana");
    semana.innerHTML = "";
    semana.append(Object.assign(document.createElement("div"), { className: "semana__encabezado" }));
    DATOS.diasCortos.forEach((d) => {
      const e = document.createElement("div");
      e.className = "semana__encabezado";
      e.textContent = d;
      semana.append(e);
    });

    const horas = document.createElement("div");
    horas.className = "semana__horas";
    for (let h = HORA_INICIO; h < HORA_FIN; h++) {
      const e = document.createElement("div");
      e.className = "semana__hora";
      e.textContent = UI.hora(h);
      horas.append(e);
    }
    semana.append(horas);

    const lab = labSel.value;
    const propuesta = franjaPropuesta();
    const conError = verificaciones.some((v) => !v.ok);

    for (let dia = 0; dia < 7; dia++) {
      const columna = document.createElement("div");
      columna.className = "semana__dia";
      for (let h = HORA_INICIO; h < HORA_FIN; h++) {
        const celda = document.createElement("div");
        celda.className = "semana__celda";
        celda.title = `Proponer turno el ${DATOS.dias[dia]} a las ${UI.hora(h)}`;
        celda.addEventListener("click", () => {
          diaSel.value = String(dia);
          desdeSel.value = String(h);
          hastaSel.value = String(Math.min(h + 4, HORA_FIN));
          actualizar();
          asistenteSel.focus();
        });
        columna.append(celda);
      }
      turnos
        .filter((t) => t.lab === lab && t.dia === dia)
        .forEach((t) => {
          if (t.estado === "vacante") {
            columna.append(bloqueTurno(t, "turno--vacante", `<b>Vacante</b><br>${UI.hora(t.desde)} a ${UI.hora(t.hasta)}`));
          } else {
            const a = UI.asistente(t.asistente);
            const clase = t.id === ultimoAsignado ? "turno--nuevo" : "";
            columna.append(bloqueTurno(t, clase, `<b>${a.nombre.split(" ")[0]}</b><br>${UI.hora(t.desde)} a ${UI.hora(t.hasta)}`));
          }
        });
      if (propuesta.dia === dia && propuesta.hasta > propuesta.desde) {
        columna.append(
          bloqueTurno(propuesta, `turno--borrador ${conError ? "con-error" : ""}`, "<b>Propuesta</b>")
        );
      }
      semana.append(columna);
    }
  }

  function dibujarVerificaciones(lista) {
    $("verificaciones").innerHTML = lista
      .map((v) => {
        const clase = v.ok ? "ok" : "falla";
        const icono = v.ok ? (v.advertencia ? "!" : "✓") : "✕";
        let barra = "";
        if (v.progreso) {
          const pct = Math.min(100, (v.progreso.nuevo / v.progreso.tope) * 100);
          barra = `<div class="barra-progreso ${v.ok ? "" : "barra-progreso--alerta"}" style="margin-top:6px"
            role="progressbar" aria-valuemin="0" aria-valuemax="${v.progreso.tope}" aria-valuenow="${v.progreso.nuevo}"
            aria-label="Horas de la semana"><span style="width:${pct}%"></span></div>`;
        }
        return `<li class="${clase}"><span class="icono" aria-hidden="true">${icono}</span>
          <div><strong>${v.titulo}</strong><small>${v.detalle}</small>${barra}</div>
          <span class="solo-lector">${v.ok ? "cumple" : "no cumple"}</span></li>`;
      })
      .join("");
  }

  function dibujarAtencion() {
    const lab = labSel.value;
    const items = turnos
      .filter((t) => t.lab === lab && (t.estado === "vacante" || t.estado === "no_cubierto"))
      .map((t) => {
        const cuando = t.dia >= 0 ? `${DATOS.dias[t.dia]} ${UI.hora(t.desde)} a ${UI.hora(t.hasta)}` : `Semana pasada, ${UI.hora(t.desde)} a ${UI.hora(t.hasta)}`;
        return t.estado === "vacante"
          ? `<li><span class="insignia insignia--alerta">Sin asignar</span> ${cuando}: el asistente renunció. Reasígnelo.</li>`
          : `<li><span class="insignia insignia--error">No cubierto</span> ${cuando}: nadie marcó entrada, el laboratorio estuvo cerrado.</li>`;
      });
    $("atencion").innerHTML = items.length ? items.join("") : "<li>Todo cubierto.</li>";
  }

  function actualizar() {
    const asistente = UI.asistente(asistenteSel.value);
    const franja = franjaPropuesta();
    const fuera = !REGLAS.disponibleEn(asistente, franja);
    $("campo-acepta").hidden = !fuera;
    if (!fuera) acepta.checked = false;

    const verificaciones = REGLAS.verificarAsignacion(asistente, franja, turnos, acepta.checked);
    dibujarVerificaciones(verificaciones);
    dibujarSemana(verificaciones);
    dibujarAtencion();

    const fallas = verificaciones.filter((v) => !v.ok);
    $("asignar").disabled = fallas.length > 0;
    $("motivo-bloqueo").textContent = fallas.length
      ? `No se puede asignar todavía: ${fallas.map((f) => f.titulo.toLowerCase()).join(", ")}.`
      : "";
  }

  $("form-turno").addEventListener("submit", (evento) => {
    evento.preventDefault();
    const franja = franjaPropuesta();
    const asistente = UI.asistente(asistenteSel.value);
    const nuevo = { id: `n${siguienteId++}`, lab: labSel.value, asistente: asistente.id, ...franja, estado: "asignado" };
    turnos.push(nuevo);
    ultimoAsignado = nuevo.id;
    cargarFormularioConservando();
    UI.toast(`Turno asignado a ${asistente.nombre}. Se le notificó.`, {
      texto: "Deshacer",
      alHacer: () => {
        turnos.splice(turnos.indexOf(nuevo), 1);
        ultimoAsignado = null;
        cargarFormularioConservando();
      },
    });
  });

  function cargarFormularioConservando() {
    const valores = [asistenteSel.value, diaSel.value, desdeSel.value, hastaSel.value];
    cargarFormulario();
    [asistenteSel.value, diaSel.value, desdeSel.value, hastaSel.value] = valores;
    actualizar();
  }

  usuarioSel.addEventListener("change", () => { cargarLaboratorios(); actualizar(); });
  [labSel, asistenteSel, diaSel, desdeSel, hastaSel, acepta].forEach((e) => e.addEventListener("change", actualizar));

  cargarLaboratorios();
  cargarFormulario();
  actualizar();
})();
