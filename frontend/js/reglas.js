// Espejo en el navegador de las reglas del dominio, para dar retroalimentacion
// inmediata. La validacion que vale es la del servidor (compulab.dominio);
// aqui solo se previenen errores antes de enviar.

window.REGLAS = (() => {
  const VIGENTES = new Set(["asignado", "ofrecido", "en_curso", "cubierto"]);

  function seTraslapan(a, b) {
    return a.dia === b.dia && a.desde < b.hasta && b.desde < a.hasta;
  }

  function turnosDe(asistenteId, turnos) {
    return turnos.filter(
      (t) => t.asistente === asistenteId && VIGENTES.has(t.estado) && t.dia >= 0 && t.dia <= 6
    );
  }

  function horasSemana(asistenteId, turnos) {
    return turnosDe(asistenteId, turnos).reduce((s, t) => s + (t.hasta - t.desde), 0);
  }

  function disponibleEn(asistente, franja) {
    return asistente.disponibilidad.some(
      ([dia, desde, hasta]) => dia === franja.dia && desde <= franja.desde && franja.hasta <= hasta
    );
  }

  // Devuelve la lista de verificaciones para asignar un turno (CU-01).
  function verificarAsignacion(asistente, franja, turnos, acepta) {
    const resultado = [];
    resultado.push({
      clave: "activo",
      ok: asistente.activo,
      titulo: "Asistente activo",
      detalle: asistente.activo ? "Puede recibir turnos" : "Renunció o fue dado de baja",
    });

    const valida = franja.hasta > franja.desde;
    resultado.push({
      clave: "franja",
      ok: valida,
      titulo: "Franja válida",
      detalle: valida ? `${UI.hora(franja.desde)} a ${UI.hora(franja.hasta)}` : "El fin debe ser posterior al inicio",
    });

    const choque = turnosDe(asistente.id, turnos).find((t) => seTraslapan(t, franja));
    resultado.push({
      clave: "traslape",
      ok: !choque,
      titulo: "Sin traslapes",
      detalle: choque
        ? `Choca con su turno en ${UI.laboratorio(choque.lab).nombre} (${UI.laboratorio(choque.lab).campus}), ${UI.hora(choque.desde)} a ${UI.hora(choque.hasta)}`
        : "Revisado en los cuatro laboratorios",
    });

    const actuales = horasSemana(asistente.id, turnos);
    const total = actuales + Math.max(0, franja.hasta - franja.desde);
    resultado.push({
      clave: "tope",
      ok: total <= asistente.tope,
      titulo: "Tope semanal de Becas",
      detalle: `${UI.horasTexto(actuales)} + ${UI.horasTexto(Math.max(0, franja.hasta - franja.desde))} = ${UI.horasTexto(total)} de ${UI.horasTexto(asistente.tope)}`,
      progreso: { usado: actuales, nuevo: total, tope: asistente.tope },
    });

    const disponible = disponibleEn(asistente, franja);
    resultado.push({
      clave: "disponibilidad",
      ok: disponible || acepta,
      advertencia: !disponible,
      titulo: "Disponibilidad declarada",
      detalle: disponible
        ? "El bloque está en su postulación"
        : acepta
          ? "Fuera de su postulación, pero el asistente lo aceptó"
          : "No lo declaró en su postulación. Solo se asigna si el asistente lo acepta.",
    });
    return resultado;
  }

  // Reservas (CU-02)
  const DURACION_MAXIMA = 2;
  const CUOTA_SEMANAL = 6;

  function laboratorioAbierto(labId, franja, turnos) {
    const cubren = turnos
      .filter((t) => t.lab === labId && t.dia === franja.dia && VIGENTES.has(t.estado))
      .sort((a, b) => a.desde - b.desde);
    let cursor = franja.desde;
    for (const t of cubren) {
      if (t.desde <= cursor && cursor < t.hasta) cursor = t.hasta;
    }
    return { abierto: cursor >= franja.hasta, turnos: cubren };
  }

  function estadoMaquina(labId, numero, franja, reservas) {
    if ((DATOS.maquinasFueraDeServicio[labId] || []).includes(numero)) return "danada";
    const ocupada = reservas.some(
      (r) => r.lab === labId && r.maquina === numero && seTraslapan(r, franja)
    );
    return ocupada ? "ocupada" : "libre";
  }

  return {
    seTraslapan,
    horasSemana,
    disponibleEn,
    verificarAsignacion,
    laboratorioAbierto,
    estadoMaquina,
    DURACION_MAXIMA,
    CUOTA_SEMANAL,
  };
})();
