// CU-03 Cerrar mes: vista previa, confirmación y archivo para Becas.
// El cálculo replica CalculadoraDePago: horas reales, recargo nocturno o de
// fin de semana y horas sobre el tope semanal registradas sin pago.

(() => {
  const $ = (id) => document.getElementById(id);
  const tarifario = DATOS.tarifario;
  let cerrado = false;

  $("tarifas").innerHTML =
    `Categoría A: <strong>${UI.moneda(tarifario.A)}</strong> por hora<br>` +
    `Categoría B: <strong>${UI.moneda(tarifario.B)}</strong> por hora<br>` +
    `Recargo nocturno (desde las 18:00) y fin de semana: <strong>${tarifario.recargo} %</strong>`;

  function lunesDe(fecha) {
    const d = new Date(`${fecha}T00:00:00`);
    const dia = (d.getDay() + 6) % 7;
    d.setDate(d.getDate() - dia);
    return d.toISOString().slice(0, 10);
  }

  function calcular() {
    const porAsistente = new Map();
    for (const [id, fecha, inicioProgramado, entrada, salida] of DATOS.marcasNoviembre) {
      if (!porAsistente.has(id)) porAsistente.set(id, []);
      porAsistente.get(id).push({ fecha, inicioProgramado, horas: salida - entrada });
    }
    const lineas = [];
    for (const [id, marcas] of porAsistente) {
      const a = UI.asistente(id);
      const acumulado = new Map();
      let base = 0, recargo = 0, sinPago = 0, monto = 0;
      marcas.sort((x, y) => (x.fecha + x.inicioProgramado).localeCompare(y.fecha + y.inicioProgramado));
      for (const m of marcas) {
        const semana = lunesDe(m.fecha);
        const previo = acumulado.get(semana) || 0;
        const pagables = Math.min(m.horas, Math.max(0, a.tope - previo));
        acumulado.set(semana, previo + m.horas);
        sinPago += m.horas - pagables;
        const diaSemana = new Date(`${m.fecha}T00:00:00`).getDay();
        const conRecargo = m.inicioProgramado >= 18 || diaSemana === 0 || diaSemana === 6;
        const tarifa = tarifario[a.categoria];
        if (conRecargo) {
          recargo += pagables;
          monto += pagables * tarifa * (1 + tarifario.recargo / 100);
        } else {
          base += pagables;
          monto += pagables * tarifa;
        }
      }
      lineas.push({ a, base, recargo, sinPago, monto: Math.round(monto * 100) / 100 });
    }
    return lineas.sort((x, y) => x.a.carne.localeCompare(y.a.carne));
  }

  const lineas = calcular();

  function dibujar() {
    $("filas").innerHTML = lineas
      .map((l) => `
        <tr class="${l.sinPago > 0 ? "con-alerta" : ""}">
          <th scope="row">${l.a.nombre}</th>
          <td>${l.a.carne}</td>
          <td>${l.a.categoria}</td>
          <td class="num">${UI.horasTexto(l.base)}</td>
          <td class="num">${UI.horasTexto(l.recargo)}</td>
          <td class="num">${l.sinPago > 0 ? `<span class="insignia insignia--alerta">${UI.horasTexto(l.sinPago)}</span>` : "0 h"}</td>
          <td class="num">${UI.moneda(l.monto)}</td>
        </tr>`)
      .join("");
    const suma = (k) => lineas.reduce((s, l) => s + l[k], 0);
    $("totales").innerHTML = `
      <td colspan="3">Total (${lineas.length} asistentes)</td>
      <td class="num">${UI.horasTexto(suma("base"))}</td>
      <td class="num">${UI.horasTexto(suma("recargo"))}</td>
      <td class="num">${UI.horasTexto(suma("sinPago"))}</td>
      <td class="num">${UI.moneda(suma("monto"))}</td>`;

    const alertas = [];
    lineas.filter((l) => l.sinPago > 0).forEach((l) => {
      alertas.push(`<div class="aviso aviso--alerta"><p><strong>${l.a.nombre}</strong> trabajó ${UI.horasTexto(l.sinPago)} sobre su tope semanal de ${UI.horasTexto(l.a.tope)}. Quedan registradas y sin pagar.</p></div>`);
    });
    DATOS.incidenciasNoviembre.forEach((i) => {
      alertas.push(`<div class="aviso aviso--error"><p><strong>${UI.asistente(i.asistente).nombre}:</strong> ${i.texto}</p></div>`);
    });
    if (cerrado) {
      alertas.unshift(`<div class="aviso aviso--exito"><p><strong>Mes cerrado.</strong> Se notificó al coordinador de Soporte sobre las alertas. El archivo para Becas está listo.</p></div>`);
    }
    $("alertas").innerHTML = alertas.join("");
  }

  function archivoBecas() {
    const encabezado = "periodo;carne;nombre;categoria;horas_base;horas_recargo;horas_no_pagadas;monto";
    const filas = lineas.map((l) =>
      ["2026-11", l.a.carne, l.a.nombre, l.a.categoria, l.base.toFixed(2), l.recargo.toFixed(2), l.sinPago.toFixed(2), l.monto.toFixed(2)].join(";")
    );
    return [encabezado, ...filas].join("\n") + "\n";
  }

  const dialogo = $("confirmar");
  $("cerrar").addEventListener("click", () => { $("entiendo").checked = false; $("confirmar-cierre").disabled = true; dialogo.showModal(); });
  $("volver").addEventListener("click", () => dialogo.close());
  $("entiendo").addEventListener("change", (e) => { $("confirmar-cierre").disabled = !e.target.checked; });
  $("confirmar-cierre").addEventListener("click", () => {
    cerrado = true;
    dialogo.close();
    $("estado-periodo").className = "insignia insignia--exito";
    $("estado-periodo").textContent = "Cerrado";
    $("cerrar").hidden = true;
    $("descargar").hidden = false;
    $("titulo-vista").textContent = "Resultado del cierre";
    dibujar();
    $("descargar").focus();
  });
  $("descargar").addEventListener("click", () => {
    const blob = new Blob([archivoBecas()], { type: "text/csv;charset=utf-8" });
    const enlace = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: "becas-2026-11.csv" });
    enlace.click();
    URL.revokeObjectURL(enlace.href);
  });

  dibujar();
})();
