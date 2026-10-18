"""Pestanas nuevas del visor (Conversar, Ensenar, Proyectos) como JavaScript inyectable.

No reescribe visor_pagina.py: `inyectar(PAGINA)` agrega este bloque justo antes de la llamada final a
iniciar(), dentro del mismo script. Usa los ayudantes de la pagina (h, vaciar, chip, tabla, PESTANAS,
RENDER, sucias, UI, D) y solo textContent: nunca asigna HTML con datos.

Uso en visor_mundo_mental.py:   pagina = inyectar(PAGINA)   antes de sustituir @@MODO@@ y @@DATOS@@.
"""

from __future__ import annotations

MARCA = "iniciar();"

EXTRA = r'''
/* ---------- pestanas nuevas: Conversar, Ensenar, Proyectos ---------- */
(function () {
  const EN_VIVO = document.querySelector('meta[name="modo"]').content === 'servir';
  [['conversar', 'Conversar'], ['ensenar', 'Enseñar'], ['proyectos', 'Proyectos']].forEach(function (p) {
    PESTANAS.push(p); sucias.add(p[0]);
  });
  async function pedir(ruta, opc) {
    const r = await fetch(ruta, opc); const t = await r.text(); let d = null;
    try { d = JSON.parse(t); } catch (e) { d = null; }
    if (!r.ok || !d) throw new Error((d && d.motivo) || ('error ' + r.status));
    return d;
  }
  function post(o) { return { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(o) }; }
  function sinServidor() {
    return h('div', { class: 'vacio', role: 'status' }, h('h2', null, 'Necesita el visor en vivo'),
      h('p', null, 'Esta pestaña envía datos al servidor local. Abre el visor con el servidor en marcha, no la foto estática.'));
  }
  function titular() {
    const d = D && D.derivado;
    if (!D || !D.hay_mente || !d) return 'Todavía no hay una mente que mostrar.';
    const a = d.adoptadas_n, v = d.vistas_n, p = d.pendientes || [];
    if (a === null || a === undefined) return 'Tierra ha visto ' + v + ' tareas, pero no hay registro de cuáles aprendió.';
    let t = 'Tierra ha aprendido ' + a + ' de ' + v + ' tareas' + (p.length ? '; ' + p.length + ' siguen sin resolverse.' : '; no queda ninguna pendiente.');
    if (d.atasco) t += ' Lleva ' + d.atasco.ciclos + ' ciclos seguidos atascada en: ' + d.atasco.tareas.join(', ') + '.';
    return t;
  }

  const resumenOriginal = RENDER.resumen;
  RENDER.resumen = function (sec) {
    sec.appendChild(h('p', { class: 'frase' }, titular()));
    resumenOriginal(sec);
  };

  RENDER.conversar = function (sec) {
    if (!EN_VIVO) { sec.appendChild(sinServidor()); return; }
    const caja = h('textarea', { rows: '3', maxlength: '2000', 'aria-label': 'Mensaje para Tierra', style: 'width:100%' });
    const aviso = h('p', { class: 'nota', role: 'status' });
    const lista = h('div', { class: 'panel', 'aria-live': 'polite' });
    async function refrescar() {
      try {
        const d = await pedir('api/conversacion'); vaciar(lista);
        if (!d.mensajes.length) { lista.appendChild(h('p', { class: 'nota' }, 'Todavía no hablaste con Tierra.')); return; }
        d.mensajes.forEach(function (m) {
          lista.appendChild(h('p', null, h('strong', null, 'Tú: '), m.usuario));
          lista.appendChild(h('p', { class: 'nota' }, h('strong', null, 'Tierra: '), m.tierra === null ? '(esperando su próximo latido…)' : m.tierra));
        });
      } catch (e) { aviso.textContent = 'No se pudo leer la conversación: ' + e.message; }
    }
    async function enviar() {
      const texto = caja.value.trim(); if (!texto) return;
      try { await pedir('api/buzon', post({ texto: texto })); caja.value = ''; aviso.textContent = 'Mensaje enviado. Tierra lo leerá en su próximo latido.'; refrescar(); }
      catch (e) { aviso.textContent = 'No se pudo enviar: ' + e.message; }
    }
    sec.appendChild(h('p', null, 'Escríbele a Tierra. Ella decide si hace caso; este visor solo deja el mensaje en el buzón.'));
    sec.appendChild(caja);
    sec.appendChild(h('div', { class: 'fila' }, h('button', { class: 'boton', type: 'button', onclick: enviar }, 'Enviar')));
    sec.appendChild(aviso); sec.appendChild(lista); refrescar();
    const t = setInterval(function () {
      if (!sec.isConnected || UI.pestana !== 'conversar') { clearInterval(t); return; }
      refrescar();
    }, 4000);
  };

  RENDER.ensenar = function (sec) {
    if (!EN_VIVO) { sec.appendChild(sinServidor()); return; }
    const nombre = h('input', { type: 'text', 'aria-label': 'Nombre de la tarea', placeholder: 'ajedrez_movimientos' });
    const reglas = h('textarea', { rows: '8', 'aria-label': 'Reglas de la tarea', style: 'width:100%' });
    const estado = h('p', { class: 'nota', role: 'status' });
    const borrador = h('div', { class: 'panel' }); borrador.hidden = true;
    const NOMBRES = { id: 'Nombre', enunciado: 'Qué debe hacer', funcion: 'Función', visibles: 'Pruebas visibles', ocultas: 'Pruebas ocultas', referencia: 'Solución de referencia (opcional)' };
    async function proponer() {
      estado.textContent = 'Pidiendo un borrador al modelo local… puede tardar.';
      try {
        const d = await pedir('api/ensenar/proponer', post({ nombre: nombre.value, reglas: reglas.value }));
        vaciar(borrador); const campos = {};
        borrador.appendChild(h('p', { class: 'nota' }, d.aviso));
        Object.keys(NOMBRES).forEach(function (k) {
          const el = (k === 'id' || k === 'funcion') ? h('input', { type: 'text', 'aria-label': NOMBRES[k] }) : h('textarea', { rows: '4', style: 'width:100%', 'aria-label': NOMBRES[k] });
          el.value = d.borrador[k]; campos[k] = el;
          borrador.appendChild(h('h3', null, NOMBRES[k])); borrador.appendChild(el);
        });
        borrador.appendChild(h('div', { class: 'fila' }, h('button', { class: 'boton', type: 'button', onclick: async function () {
          const cuerpo = {}; Object.keys(campos).forEach(function (k) { cuerpo[k] = campos[k].value; });
          try { const r = await pedir('api/ensenar/guardar', post(cuerpo)); estado.textContent = r.motivo; borrador.hidden = true; }
          catch (e) { estado.textContent = 'No se guardó: ' + e.message; }
        } }, 'Aprobar y guardar')));
        borrador.hidden = false; estado.textContent = 'Revisa el borrador y corrígelo si hace falta.';
      } catch (e) { estado.textContent = 'No se pudo proponer: ' + e.message; }
    }
    sec.appendChild(h('p', null, 'Escribe las reglas de lo que quieres que Tierra aprenda (por ejemplo, las del ajedrez). El modelo propone una tarea con pruebas; tú la revisas y, si la apruebas, Tierra la intentará con las mismas pruebas que las demás.'));
    sec.appendChild(h('div', { class: 'fila' }, h('label', null, 'Nombre ', nombre)));
    sec.appendChild(reglas);
    sec.appendChild(h('div', { class: 'fila' }, h('button', { class: 'boton', type: 'button', onclick: proponer }, 'Proponer borrador')));
    sec.appendChild(estado); sec.appendChild(borrador);
  };

  RENDER.proyectos = function (sec) {
    const d = D && D.derivado;
    sec.appendChild(h('p', { class: 'frase' }, titular()));
    if (!d || !d.nodos) { sec.appendChild(h('p', null, 'Sin datos todavía.')); return; }
    sec.appendChild(h('p', { class: 'nota' }, 'Una tarjeta por componente. "Sin datos todavía" significa que no dejó ningún archivo en .mente, no que esté apagado.'));
    const ids = Object.keys(d.nodos).sort(function (a, b) { return (d.nodos[b].datos ? 1 : 0) - (d.nodos[a].datos ? 1 : 0); });
    sec.appendChild(h('div', { class: 'tarjetas' }, ids.map(function (id) {
      const info = d.nodos[id];
      return h('div', { class: 'tarjeta' }, h('h3', null, id),
        h('p', null, chip(info.datos ? 'Con actividad' : 'Sin datos todavía', info.datos ? 'ok' : 'pend')),
        info.detalle.length ? h('ul', null, info.detalle.map(function (t) { return h('li', null, t); })) : h('p', { class: 'nota' }, 'Nada que mostrar.'));
    })));
    const serie = d.serie_adoptadas || [];
    if (serie.length) {
      sec.appendChild(h('h2', null, 'Últimos ciclos de Tierra'));
      const filas = []; let ant = 0;
      serie.forEach(function (v, i) { filas.push([String(i + 1), String(v), (v - ant >= 0 ? '+' : '') + (v - ant)]); ant = v; });
      sec.appendChild(tabla(['Ciclo', 'Tareas aprendidas hasta ahí', 'Nuevas en este ciclo'], filas.slice(-15)));
    }
  };
})();
'''


def inyectar(pagina: str) -> str:
    i = pagina.rfind(MARCA)
    if i < 0:
        raise ValueError("No se encontro la llamada final a iniciar() en la pagina")
    return pagina[:i] + EXTRA + "\n" + pagina[i:]
