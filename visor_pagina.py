# -*- coding: utf-8 -*-
"""Visor de Mundo Mental (archivo 2 de 3): la página completa (HTML + CSS + JavaScript).

No contiene datos: visor_mundo_mental.py sustituye @@MODO@@ y @@DATOS@@.
Regla de seguridad: el JavaScript nunca asigna HTML con datos; todo se crea con textContent.
"""

PAGINA = r"""<!DOCTYPE html>
<html lang="es" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="modo" content="@@MODO@@">
<title>Mundo Mental · visor</title>
<style>
:root{--fondo:#0f1420;--panel:#171d2c;--panel2:#1f2739;--borde:#34405d;--texto:#e8ebf4;--suave:#aab3c8;--acento:#7aa2ff;--verde:#4cc38a;--ambar:#f0b429;--rojo:#ff8f8f}
:root[data-theme=light]{--fondo:#f4f6fb;--panel:#ffffff;--panel2:#eef1f8;--borde:#b9c2d6;--texto:#1b2130;--suave:#4a5369;--acento:#2347b8;--verde:#11704a;--ambar:#8a5700;--rojo:#a42b2b}
*{box-sizing:border-box}
html{font-size:16px}
body{margin:0;background:var(--fondo);color:var(--texto);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;line-height:1.55}
body.presentacion{font-size:1.3rem}
.salto{position:absolute;left:-999px}.salto:focus{left:8px;top:8px;background:var(--panel);padding:.5em;z-index:50}
:focus-visible{outline:3px solid var(--acento);outline-offset:2px}
.barra-fija{position:sticky;top:0;z-index:20;background:var(--panel);border-bottom:1px solid var(--borde)}
.cabecera{display:flex;flex-wrap:wrap;align-items:center;gap:.5em 1.25em;padding:.7em 1.5em}
.cabecera h1{margin:0;font-size:1.3em}
.estado{flex:1;color:var(--suave);font-size:.85em}
.boton{background:var(--panel2);color:var(--texto);border:1px solid var(--borde);border-radius:.5em;padding:.45em .9em;font:inherit;cursor:pointer}
.boton:hover{border-color:var(--acento)}.boton.peq{padding:.2em .6em;font-size:.85em}
[role=tablist]{display:flex;gap:.2em;overflow-x:auto;padding:0 1.25em}
[role=tab]{background:none;border:0;border-bottom:3px solid transparent;color:var(--suave);padding:.7em 1em;font:inherit;cursor:pointer;white-space:nowrap}
[role=tab][aria-selected=true]{color:var(--texto);border-bottom-color:var(--acento);font-weight:600}
main{max-width:1200px;margin:0 auto;padding:1.5em}
body.presentacion main{max-width:1500px}
body.presentacion .tecnico{display:none!important}
h2{font-size:1.25em;margin:1.2em 0 .5em}h3{font-size:1.05em;margin:.2em 0 .4em}
.tarjetas{display:grid;grid-template-columns:repeat(auto-fit,minmax(14em,1fr));gap:1em;margin:1em 0}
.tarjeta,.panel{background:var(--panel);border:1px solid var(--borde);border-radius:.8em;padding:1em 1.2em}
.panel{margin:1em 0}
.tarjeta h3{color:var(--suave);font-size:.95em;font-weight:600;margin:0}
.num{font-size:2.1em;font-weight:700;margin:.15em 0;line-height:1.15}
.nota{color:var(--suave);font-size:.85em;margin:0}
.barra{display:flex;height:1.3em;border-radius:.65em;overflow:hidden;background:var(--panel2);border:1px solid var(--borde)}
.b-ok{background:var(--verde)}.b-pend{background:var(--ambar)}
.leyenda{color:var(--suave);font-size:.9em}
.punto{display:inline-block;width:.8em;height:.8em;border-radius:50%;margin-right:.3em;vertical-align:middle}
.punto.ok{background:var(--verde)}.punto.pend{background:var(--ambar)}.punto.mal{background:var(--rojo)}
.frase{font-size:1.25em;margin:1em 0}
.aviso{border:2px solid var(--ambar);background:var(--panel);border-radius:.8em;padding:.8em 1.1em;margin:1em 0}
.aviso.info{border-color:var(--acento)}
.vacio{border:2px dashed var(--borde);border-radius:.8em;padding:1em 1.4em;margin:1em 0;background:var(--panel)}
.chip{display:inline-block;border:1px solid var(--borde);border-radius:1em;padding:0 .6em;font-size:.85em;background:var(--panel2);white-space:nowrap}
.chip.ok{color:var(--verde);border-color:var(--verde)}.chip.pend{color:var(--ambar);border-color:var(--ambar)}.chip.mal{color:var(--rojo);border-color:var(--rojo)}
.tabla-scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:.92em}
th,td{text-align:left;padding:.45em .7em;border-bottom:1px solid var(--borde);vertical-align:top}
th{color:var(--suave);font-weight:600}
code,pre{font-family:ui-monospace,Consolas,"Cascadia Mono",monospace}
pre.codigo{background:var(--panel2);border:1px solid var(--borde);border-radius:.6em;padding:.8em 1em;overflow:auto;font-size:.85em;max-height:28em;line-height:1.45}
.tok-kw{color:var(--acento);font-weight:600}.tok-str{color:var(--verde)}.tok-com{color:var(--suave);font-style:italic}.tok-num{color:var(--ambar)}.tok-bi{color:var(--rojo)}.tok-fn{font-weight:700}
.fila{display:flex;flex-wrap:wrap;gap:.6em 1em;align-items:center;margin:.6em 0}
input[type=search],select{background:var(--panel2);color:var(--texto);border:1px solid var(--borde);border-radius:.5em;padding:.4em .6em;font:inherit}
input[type=range]{flex:1;min-width:12em;accent-color:var(--acento)}
.dos{display:grid;grid-template-columns:minmax(0,2.2fr) minmax(16em,1fr);gap:1em;align-items:start}
@media (max-width:860px){.dos{grid-template-columns:1fr}}
svg.mapa,svg.grafica{width:100%;height:auto;background:var(--panel);border:1px solid var(--borde);border-radius:.8em}
.nodo{cursor:pointer}.nodo rect{fill:var(--panel2);stroke:var(--borde);stroke-width:2}
.nodo.con rect{stroke:var(--verde);stroke-width:3}.nodo.sin rect{stroke:var(--suave);stroke-dasharray:6 5}
.nodo.sel rect{fill:var(--borde)}
.n-nombre{fill:var(--texto);font-size:16px;font-weight:700}.n-tag{fill:var(--suave);font-size:12px}
.nodo.con .n-tag{fill:var(--verde)}
.arista{stroke:var(--suave);stroke-width:2}.punta{fill:var(--suave)}
.etiqueta-arista{fill:var(--suave);font-size:12px;paint-order:stroke;stroke:var(--panel);stroke-width:4px}
.g-eje{stroke:var(--borde);stroke-width:1}.g-linea{stroke:var(--acento);stroke-width:2.5;fill:none}
.g-txt{fill:var(--suave);font-size:12px}.g-tit{fill:var(--texto);font-size:13px}
.g-ok{fill:var(--verde)}.g-pend{fill:var(--ambar)}.g-mal{fill:var(--rojo)}
.g-nota{stroke:var(--ambar);stroke-width:2;stroke-dasharray:6 4}.g-nota-txt{fill:var(--ambar);font-size:13px;font-weight:600}
.pasos{list-style:none;display:flex;flex-wrap:wrap;gap:.5em;padding:0;margin:1em 0}
.pasos li{flex:1;min-width:8em;padding:.5em .7em;border:1px solid var(--borde);border-radius:.6em;background:var(--panel);color:var(--suave);transition:background .2s}
.pasos li.activo{border-color:var(--acento);background:var(--panel2);color:var(--texto);font-weight:600}
.pasos li.hecho{color:var(--verde)}
.tira{display:flex;overflow-x:auto;padding-bottom:.3em}
.celda{flex:none;width:1.15em;height:1.5em;text-align:center;font-size:.72em;line-height:1.9em;border-right:1px solid var(--panel)}
.celda.R{background:var(--verde);color:var(--fondo)}.celda.P{background:var(--ambar);color:var(--fondo)}.celda.F{background:var(--rojo);color:var(--fondo)}
.celda.n,.celda.q{background:var(--panel2);color:var(--suave)}
dt{font-weight:700;margin-top:.8em}dd{margin:.1em 0 0 0;color:var(--suave)}
details{margin:.8em 0}summary{cursor:pointer;font-weight:600}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important;scroll-behavior:auto!important}}
</style>
</head>
<body>
<a class="salto" href="#contenido">Saltar al contenido</a>
<div class="barra-fija">
  <div class="cabecera">
    <h1>Mundo Mental</h1>
    <span class="estado" id="estado" role="status">Cargando…</span>
    <button class="boton" id="btn-tema" type="button" aria-pressed="false">Tema claro</button>
    <button class="boton" id="btn-pres" type="button" aria-pressed="false">Modo presentación</button>
  </div>
  <div role="tablist" id="pestanas" aria-label="Secciones del visor"></div>
</div>
<main id="contenido"></main>
<script id="datos-incrustados" type="application/json">@@DATOS@@</script>
<script>
(function(){
"use strict";
const SD="sin dato";
const PESTANAS=[["resumen","Resumen"],["palacio","El palacio"],["ciclo","Un ciclo de Tierra"],["tareas","Tareas"],["libro","El Libro"],["tiempo","Línea de tiempo"],["glosario","Cómo se lee esto"]];
const VEL=[6000,3500,1800];
const PASOS=["1. Analista","2. Controladora","3. Lectora","4. Programadora","5. Adopción","6. Informe"];
const UI={pestana:"resumen",nodo:"Tierra",ciclo:null,seguir:true,paso:0,jugando:false,vel:1,estado:"todas",busca:"",codigo:null,ficha:null,buscaFicha:"",abiertos:{},pres:false,ultimo:null};
const sucias=new Set(PESTANAS.map(p=>p[0]));
let D=null,temporizador=null,refs={};

/* ---------- utilidades de DOM (todo con textContent) ---------- */
function anadir(e,...hijos){for(const c of hijos.flat(Infinity)){if(c===null||c===undefined||c===false)continue;e.appendChild(c.nodeType?c:document.createTextNode(String(c)));}return e;}
function h(tag,attrs,...hijos){const e=document.createElement(tag);if(attrs){for(const k in attrs){const v=attrs[k];if(v===null||v===undefined||v===false)continue;if(k==="class")e.className=v;else if(k.startsWith("on"))e.addEventListener(k.slice(2),v);else e.setAttribute(k,v===true?"":String(v));}}return anadir(e,hijos);}
function s(tag,attrs,...hijos){const e=document.createElementNS("http://www.w3.org/2000/svg",tag);if(attrs){for(const k in attrs){const v=attrs[k];if(v===null||v===undefined||v===false)continue;e.setAttribute(k,String(v));}}return anadir(e,hijos);}
function vaciar(e){while(e.firstChild)e.removeChild(e.firstChild);}
function fmt(v){if(v===null||v===undefined)return SD;if(typeof v==="string")return v===""?"(vacío)":v;if(typeof v==="object"){const t=JSON.stringify(v);return t.length>300?t.slice(0,300)+"…":t;}return String(v);}
function num(v){return typeof v==="number"?v.toLocaleString("es"):SD;}
function fecha(iso){const d=new Date(iso);return(typeof iso!=="string"||isNaN(d))?SD:d.toLocaleString("es",{dateStyle:"medium",timeStyle:"medium"});}
function fechaCorta(iso){const d=new Date(iso);return(typeof iso!=="string"||isNaN(d))?SD:d.toLocaleDateString("es",{day:"numeric",month:"short"})+" "+d.toLocaleTimeString("es",{hour:"2-digit",minute:"2-digit"});}
function lista(v){if(Array.isArray(v))return v.length+(v.length?" ("+v.slice(0,6).join(", ")+(v.length>6?"…":"")+")":"");return v===null||v===undefined?SD:fmt(v);}
function claseEstado(e){return["resuelta","adoptada","verificado"].includes(e)?"ok":["parcial","pendiente"].includes(e)?"pend":["fallida","rechazada"].includes(e)?"mal":"";}
function chip(t,c){return h("span",{class:"chip "+(c||"")},t);}
function chipEstado(e){return chip(e===null||e===undefined?SD:String(e),claseEstado(e));}
function tarjeta(t,v,n){return h("div",{class:"tarjeta"},h("h3",null,t),h("p",{class:"num"},v),h("p",{class:"nota"},n));}
function tabla(cabs,filas){return h("div",{class:"tabla-scroll"},h("table",null,h("thead",null,h("tr",null,cabs.map(x=>h("th",{scope:"col"},x)))),h("tbody",null,filas.map(f=>h("tr",null,f.map(c=>h("td",null,c)))))));}
function nv(x){return x===undefined||x===null?SD:x;}
function detalles(titulo,clave,...hijos){return h("details",{class:"tecnico",open:UI.abiertos[clave]?true:null,ontoggle:e=>{UI.abiertos[clave]=e.target.open;}},h("summary",null,titulo),...hijos);}

/* ---------- resaltado de sintaxis hecho a mano ---------- */
const KW=new Set("def return if elif else for while in not and or is None True False import from as class try except finally with lambda pass break continue raise yield assert global nonlocal del".split(" "));
const BI=new Set("len range sum min max sorted list dict set tuple str int float bool enumerate zip map filter any all abs print isinstance reversed round".split(" "));
function resaltar(codigo){
  const code=h("code");
  if(typeof codigo!=="string"){code.textContent=SD;return h("pre",{class:"codigo",tabindex:"0"},code);}
  const re=/(#[^\n]*)|("{3}[\s\S]*?"{3}|'{3}[\s\S]*?'{3}|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)/g;
  let ultimo=0,m,prevDef=false;
  while((m=re.exec(codigo))!==null){
    if(m.index>ultimo)code.appendChild(document.createTextNode(codigo.slice(ultimo,m.index)));
    let c=null;
    if(m[1])c="tok-com";else if(m[2])c="tok-str";else if(m[3])c="tok-num";
    else if(m[4]){if(prevDef)c="tok-fn";else if(KW.has(m[4]))c="tok-kw";else if(BI.has(m[4]))c="tok-bi";prevDef=(m[4]==="def");}
    code.appendChild(c?h("span",{class:c},m[0]):document.createTextNode(m[0]));
    ultimo=re.lastIndex;
  }
  if(ultimo<codigo.length)code.appendChild(document.createTextNode(codigo.slice(ultimo)));
  return h("pre",{class:"codigo",tabindex:"0"},code);
}

/* ---------- pantallas vacías ---------- */
const EXPLICA={
 palacio:"El mapa se dibuja siempre, pero cada pieza dirá «sin datos en esta carpeta» hasta que existan archivos reales en .mente.",
 ciclo:"Aquí podrás recorrer, paso a paso, uno de los ciclos de trabajo de Tierra (analista, controladora, lectora, programadora, adopción e informe) con los datos reales de ese ciclo. Aparecerá cuando exista .mente/trabajo/ciclos.jsonl.",
 tareas:"Aquí verás la tabla de tareas que Tierra ha visto, cuáles adoptó, el código adoptado y cuánto se repiten las pendientes. Aparecerá cuando existan ciclos.jsonl y adoptadas.json.",
 libro:"Aquí verás las fichas del Libro (texto, ejemplo y prueba de cada una). Aparecerá cuando exista .mente/trabajo/libro.jsonl.",
 tiempo:"Aquí verás cómo crece el número de tareas adoptadas ciclo a ciclo y el resultado de cada ciclo. Aparecerá cuando exista ciclos.jsonl."};
function vacio(id){return h("div",{class:"vacio",role:"status"},h("h2",null,"No hay datos todavía"),h("p",null,EXPLICA[id]));}
function bannerVacio(){
  const motivo=D.demo?"Modo demostración (--demo-datos): no se lee ninguna carpeta, así que no hay datos que mostrar."
   :!D.hay_mente?"No se encontró la carpeta «"+D.raiz+"». Si Tierra todavía no ha trabajado, es lo esperado."
   :"La carpeta existe, pero todavía no contiene ciclos de trabajo.";
  return h("div",{class:"vacio",role:"status"},h("h2",null,"No hay datos todavía"),h("p",null,motivo),
   h("p",null,"Cuando Tierra trabaje y escriba sus archivos en .mente, este visor mostrará lo que esos archivos contengan, sin añadir nada. Las demás pestañas explican qué verás en cada una."));
}

/* ---------- 1. Resumen ---------- */
function rResumen(sec){
  const d=D.derivado,c=D.ciclos,ad=d.adoptadas_n;
  if(!D.hay_mente||c.validas===0)sec.appendChild(bannerVacio());
  if(c.recortado)sec.appendChild(h("div",{class:"aviso info",role:"status"},"ciclos.jsonl tiene "+num(c.lineas)+" líneas (más de "+num(c.umbral)+"): se muestran solo los últimos "+num(c.lista.length)+" ciclos."));
  sec.appendChild(h("div",{class:"tarjetas"},
    tarjeta("Tareas adoptadas",ad===null?SD:ad+" de "+d.vistas_n,ad===null?"No se encontró adoptadas.json.":"«"+d.vistas_n+"» son las tareas distintas que aparecen en los datos; el tamaño del banco no se guarda en .mente."),
    tarjeta("Ciclos de trabajo registrados",c.existe?num(c.validas):SD,c.existe?"Líneas válidas de ciclos.jsonl.":"No se encontró ciclos.jsonl."),
    tarjeta("Fichas verificadas en el Libro",d.fichas_verificadas===null?SD:num(d.fichas_verificadas),d.fichas_verificadas===null?"No se encontró libro.jsonl.":"de "+num(D.libro.fichas.length)+" fichas únicas."),
    tarjeta("Fallos de ciclo",SD,"Este dato no se guarda en .mente: solo existe en memoria mientras Tierra funciona.")));
  if(ad!==null&&d.vistas_n>0){
    const pend=d.vistas_n-ad,p=ad/d.vistas_n*100;
    sec.appendChild(h("div",{class:"panel"},h("h2",null,"Progreso del banco"),
      h("div",{class:"barra",role:"img","aria-label":ad+" tareas adoptadas y "+pend+" pendientes, de "+d.vistas_n+" vistas"},h("span",{class:"b-ok",style:"width:"+p+"%"}),h("span",{class:"b-pend",style:"width:"+(100-p)+"%"})),
      h("p",{class:"leyenda"},h("span",{class:"punto ok"}),"Adoptadas: "+ad+"   ",h("span",{class:"punto pend"}),"Pendientes: "+pend)));
  }
  const frase=ad===null?"No hay adoptadas.json, así que no se puede decir cuántas tareas ha adoptado Tierra."
    :"Tierra ha adoptado "+ad+" de "+d.vistas_n+" tareas vistas"+(c.existe?" en "+num(c.validas)+" ciclos de trabajo registrados.":".");
  sec.appendChild(h("p",{class:"frase"},frase));
  if(d.pendientes&&d.pendientes.length)sec.appendChild(h("p",null,"Tareas pendientes: ",d.pendientes.map((t,i)=>[i?", ":"",h("code",null,t)]),"."));
  if(d.atasco)sec.appendChild(h("div",{class:"aviso",role:"status"},h("strong",null,"Tierra está atascada en: "),d.atasco.tareas.join(", ")+". ","Estas tareas pendientes salen idénticas en los últimos "+d.atasco.ciclos+" ciclos."));
  sec.appendChild(detalles("Estado del motor (motor.json)","motor",D.motor.existe?(D.motor.valores.length?tabla(["Clave","Valor"],D.motor.valores.map(v=>[h("code",null,v.clave),v.valor])):h("p",null,"El archivo no se pudo leer"+(D.motor.error?" ("+D.motor.error+")":"")+".")):h("p",null,"No se encontró motor.json.")));
  sec.appendChild(detalles("Archivos de la memoria","archivos",D.archivos.length?tabla(["Archivo","Tamaño (bytes)","Modificado","Líneas"],D.archivos.map(a=>[h("code",null,a.ruta),num(a.tamano),fecha(a.modificado),num(a.lineas)])):h("p",null,"No hay archivos .json ni .jsonl en la carpeta."),D.archivos_truncado?h("p",null,"Lista recortada a los primeros archivos."):null));
  sec.appendChild(detalles("Calidad de la lectura","calidad",h("ul",null,
    h("li",null,"ciclos.jsonl: "+num(c.validas)+" líneas válidas, "+num(c.corruptas)+" corruptas saltadas."),
    h("li",null,"libro.jsonl: "+num(D.libro.lineas_ficha)+" líneas de ficha ("+num(D.libro.fichas.length)+" fichas únicas), "+num(D.libro.otras_lineas)+" líneas de otros tipos, "+num(D.libro.corruptas)+" corruptas saltadas."),
    h("li",null,"adoptadas.json: "+(D.adoptadas.existe?(D.adoptadas.error?"no se pudo leer ("+D.adoptadas.error+")":"leído"):"no existe")+"."))));
}

/* ---------- 2. El palacio ---------- */
const NODOS=[
 {id:"Curiosidad",x:120,y:70,mod:"curiosidad.py",txt:"Detecta vacíos en la Biblioteca y formula preguntas ordenadas por prioridad."},
 {id:"Biblioteca",x:120,y:190,mod:"biblioteca.py",txt:"La memoria del palacio: episódica, semántica, procedimental y urbanística."},
 {id:"Corazón",x:120,y:310,mod:"corazon.py",txt:"Propone reformas candidatas, inspecciona y protege los conocimientos."},
 {id:"Calles",x:120,y:430,mod:"calles.py",txt:"Mensajes tipados entre los componentes."},
 {id:"Evidencia",x:400,y:100,mod:"evidencia.py",txt:"Validador independiente: solo promueve resultados reproducibles."},
 {id:"Observación",x:400,y:230,mod:"observacion.py",txt:"Guardián y Centinela: detectan incidencias y aíslan zonas."},
 {id:"Viabilidad",x:400,y:360,mod:"viabilidad_01.py",txt:"Mide el rendimiento, sin optimizar."},
 {id:"Tierra",x:690,y:230,mod:"tierra_viva.py",grande:true,txt:"El primer Aspecto con vida continua. Late sobre un Tejido, razona con un modelo local solo cuando su fórmula de interés está indecisa y, cuando hay calma, trabaja sola resolviendo tareas de un banco de programación bajo Autoridad. Sus roles: analista, controladora, lectora, internalizadora y programadora; un ciclo adopta una solución solo si pasa las pruebas y no empeora lo ya adoptado."},
 {id:"Autoridad",x:690,y:420,mod:"autoridad.py",txt:"Ninguna acción es irreversible: todo se ejecuta con reversa y las zonas protegidas se bloquean."},
 {id:"Libro",x:895,y:110,mod:"libro.py",apoyo:true,txt:"Componente de apoyo de Tierra: fichas de conocimiento de programación (texto, ejemplo, prueba, procedencia, licencia y estado). La lectora lee de aquí."},
 {id:"Modelo local",x:895,y:350,mod:"razonador.py",apoyo:true,txt:"Componente de apoyo de Tierra: modelo local (Qwen2.5-3B vía llama.cpp). Solo se consulta cuando la fórmula de interés está indecisa."}];
const ARISTAS=[["Curiosidad","Biblioteca","detecta vacíos"],["Tierra","Autoridad","actúa bajo"],["Tierra","Libro","lee fichas"],["Tierra","Modelo local","consulta si duda"]];
function borde(a,b){const dx=b.x-a.x,dy=b.y-a.y,t=Math.min(dx!==0?(a.w/2)/Math.abs(dx):Infinity,dy!==0?(a.h/2)/Math.abs(dy):Infinity);return{x:a.x+dx*t,y:a.y+dy*t};}
function pintarNodo(){
  const r=refs.palacio;if(!r)return;
  const n=NODOS.find(x=>x.id===UI.nodo),ev=D.derivado.nodos[n.id]||{datos:false,detalle:[]};
  for(const id in r.g){r.g[id].setAttribute("aria-pressed",String(id===UI.nodo));r.g[id].classList.toggle("sel",id===UI.nodo);}
  vaciar(r.panel);
  anadir(r.panel,h("h3",null,n.id),h("p",null,chip(ev.datos?"con datos":"sin datos en esta carpeta",ev.datos?"ok":""),n.apoyo?" ":null,n.apoyo?chip("componente de apoyo"):null),
    h("p",null,n.txt),h("h3",null,"Datos reales que lo alimentan"),
    ev.detalle.length?h("ul",null,ev.detalle.map(t=>h("li",null,t))):h("p",null,"Ninguno en esta carpeta."),
    h("p",null,"Módulo: ",h("code",null,n.mod)));
}
function rPalacio(sec){
  const nodos=NODOS.map(n=>Object.assign({w:n.grande?190:170,h:n.grande?84:60},n)),por={};nodos.forEach(n=>por[n.id]=n);
  const svg=s("svg",{viewBox:"0 0 1000 500",class:"mapa",role:"group","aria-label":"Mapa de Aspectos y módulos de Mundo Mental"});
  svg.appendChild(s("defs",null,s("marker",{id:"flecha",viewBox:"0 0 10 10",refX:"9",refY:"5",markerWidth:"7",markerHeight:"7",orient:"auto"},s("path",{d:"M0,0 L10,5 L0,10 z",class:"punta"}))));
  ARISTAS.forEach(([a,b,t])=>{const p1=borde(por[a],por[b]),p2=borde(por[b],por[a]);
    svg.appendChild(s("line",{x1:p1.x,y1:p1.y,x2:p2.x,y2:p2.y,class:"arista","marker-end":"url(#flecha)"}));
    svg.appendChild(s("text",{x:(p1.x+p2.x)/2,y:(p1.y+p2.y)/2-6,"text-anchor":"middle",class:"etiqueta-arista"},t));});
  const g={};
  nodos.forEach(n=>{const ev=D.derivado.nodos[n.id]||{datos:false};
    const e=s("g",{class:"nodo "+(ev.datos?"con":"sin"),tabindex:"0",role:"button","aria-pressed":"false","aria-label":n.id+": "+(ev.datos?"con datos":"sin datos en esta carpeta")},
      s("rect",{x:n.x-n.w/2,y:n.y-n.h/2,width:n.w,height:n.h,rx:n.apoyo?28:10}),
      s("text",{x:n.x,y:n.y-4,"text-anchor":"middle",class:"n-nombre"},n.id),
      s("text",{x:n.x,y:n.y+16,"text-anchor":"middle",class:"n-tag"},(ev.datos?"● con datos":"○ sin datos en esta carpeta")));
    const elegir=()=>{UI.nodo=n.id;pintarNodo();};
    e.addEventListener("click",elegir);e.addEventListener("keydown",ev2=>{if(ev2.key==="Enter"||ev2.key===" "){ev2.preventDefault();elegir();}});
    g[n.id]=e;svg.appendChild(e);});
  const panel=h("aside",{class:"panel","aria-live":"polite","aria-label":"Detalle del elemento elegido"});
  refs.palacio={g,panel};
  sec.appendChild(h("p",null,"Haz clic (o Intro) en una pieza para ver qué hace y qué datos reales la alimentan. El borde verde continuo significa «con datos»; el discontinuo, «sin datos en esta carpeta»."));
  sec.appendChild(h("div",{class:"dos"},svg,panel));
  sec.appendChild(h("p",{class:"nota"},"Solo se dibujan las relaciones que describe el texto del proyecto. No se dibuja ninguna otra flecha (por ejemplo, de Calles, Evidencia, Observación o Viabilidad) aunque probablemente existan. Los óvalos son componentes de apoyo de Tierra; los rectángulos, Aspectos y módulos."));
  pintarNodo();
}

/* ---------- 3. Un ciclo de Tierra ---------- */
function parar(){UI.jugando=false;clearTimeout(temporizador);temporizador=null;}
function tic(){clearTimeout(temporizador);if(!UI.jugando)return;temporizador=setTimeout(()=>{if(UI.paso<5){UI.paso++;pintarCiclo();tic();}else{parar();pintarCiclo();}},VEL[UI.vel]);}
function alternar(){if(UI.jugando){parar();}else{if(UI.paso>=5)UI.paso=0;UI.jugando=true;tic();}pintarCiclo();}
function fichaPorId(){const m={};D.libro.fichas.forEach(f=>{if(f.id)m[f.id]=f;});return m;}
function detallePaso(c,p){
  const t=c.tareas;
  if(p===0){const a=c.analisis;if(!a)return[h("p",null,SD)];
    return[h("p",null,"El analista revisa los conceptos que Tierra conoce y los clasifica según su fiabilidad y sus ejemplos."),
      tabla(["Medida","Valor"],[["Total de conceptos",nv(a.total)],["Débiles",lista(a.debiles)],["Con pocos ejemplos",lista(a.pocos_ejemplos)],["Sólidos",lista(a.solidos)],["Redacción",fmt(a.redaccion)]])];}
  if(p===1){const k=c.curiosidad;
    return[h("p",null,"La controladora reparte el presupuesto del ciclo entre las preguntas de la Curiosidad."),
      tabla(["Medida","Valor"],[["Presupuesto",nv(c.presupuesto)],["Siguiente pregunta",k?fmt(k.siguiente):SD],["Preguntas pendientes",k?fmt(k.pendientes):SD]]),
      k&&k.reparto&&typeof k.reparto==="object"?tabla(["Pregunta","Presupuesto asignado"],Object.entries(k.reparto).slice(0,8).map(([a,b])=>[a,fmt(b)])):null];}
  if(!t)return[h("p",null,SD)];
  if(p===2){const m=fichaPorId();
    return[h("p",null,"Para cada tarea, la lectora busca fichas verificadas en el Libro que puedan ayudar."),
      t.length?tabla(["Tarea","Fichas consultadas"],t.map(x=>[h("code",null,x.tarea_id),Array.isArray(x.fichas_consultadas)?(x.fichas_consultadas.length?x.fichas_consultadas.map(id=>m[id]&&m[id].titulo?m[id].titulo:id+" (no está en el libro leído)").join("; "):"ninguna"):SD])):h("p",null,"En este ciclo no se intentó ninguna tarea.")];}
  if(p===3)return[h("p",null,"La programadora intenta resolver cada tarea, con varios intentos. «Origen: libro» significa que se reutilizó un ejemplo del Libro; «modelo», que lo escribió el modelo local."),
      t.length?tabla(["Tarea","Estado","Origen","Intentos","Candidata lista"],t.map(x=>[h("code",null,x.tarea_id),chipEstado(x.estado),x.origen===undefined?SD:(x.origen===null?"ninguno (null)":x.origen),nv(x.intentos),x.candidata_lista===undefined?SD:(x.candidata_lista?"sí":"no")])):h("p",null,"En este ciclo no se intentó ninguna tarea.")];
  if(p===4)return[h("p",null,"Una solución solo se adopta si pasa las pruebas y no empeora lo ya adoptado. Autoridad ejecuta la adopción con reversa."),
      t.length?tabla(["Tarea","Adopción","Motivo","Regresiones","Ficha creada"],t.map(x=>[h("code",null,x.tarea_id),x.adopcion===undefined?"sin registro de adopción":chipEstado(x.adopcion),nv(x.motivo),Array.isArray(x.regresiones)?(x.regresiones.length?x.regresiones.join(", "):"ninguna"):SD,nv(x.ficha)])):h("p",null,"En este ciclo no se intentó ninguna tarea.")];
  const r=c.resumen;
  return[h("p",null,"El ciclo termina con un informe que se guarda como una línea de ciclos.jsonl."),
    tabla(["Medida","Valor"],[["Resueltas",r?nv(r.resuelta):SD],["Parciales",r?nv(r.parcial):SD],["Fallidas",r?nv(r.fallida):SD],["Tareas omitidas (ya superadas)",c.omitidas?(c.omitidas.length?c.omitidas.length+" ("+c.omitidas.slice(0,6).join(", ")+(c.omitidas.length>6?"…":"")+")":"ninguna"):SD]])];
}
function pintarCiclo(){
  const r=refs.ciclo;if(!r||!r.rango.isConnected)return;
  const c=D.ciclos.lista[UI.ciclo];if(!c)return;
  r.rango.value=String(UI.ciclo);
  r.salida.textContent="Ciclo "+num(D.ciclos.desplazamiento+UI.ciclo+1)+" de "+num(D.ciclos.validas)+" · "+fecha(c.momento);
  r.pasos.forEach((li,i)=>{li.className=i===UI.paso?"activo":(i<UI.paso?"hecho":"");if(i===UI.paso)li.setAttribute("aria-current","step");else li.removeAttribute("aria-current");});
  vaciar(r.detalle);anadir(r.detalle,h("h3",null,PASOS[UI.paso]),detallePaso(c,UI.paso));
  r.jugar.textContent=UI.jugando?"Pausa":"Reproducir";
}
function rCiclo(sec){
  const cs=D.ciclos.lista;
  if(!cs.length){sec.appendChild(vacio("ciclo"));return;}
  if(UI.seguir||UI.ciclo===null||UI.ciclo>=cs.length)UI.ciclo=cs.length-1;
  const salida=h("output",{"aria-live":"polite"});
  const rango=h("input",{type:"range",min:"0",max:String(cs.length-1),value:String(UI.ciclo),"aria-label":"Elegir ciclo de trabajo",oninput:e=>{UI.ciclo=+e.target.value;UI.seguir=false;UI.paso=0;parar();pintarCiclo();}});
  const jugar=h("button",{class:"boton",type:"button",onclick:alternar},"Reproducir");
  const veloc=h("select",{"aria-label":"Velocidad",onchange:e=>{UI.vel=+e.target.value;if(UI.jugando)tic();}},["Lenta","Normal","Rápida"].map((t,i)=>h("option",{value:i,selected:UI.vel===i},t)));
  const pasos=PASOS.map(t=>h("li",null,t));
  const detalle=h("div",{class:"panel","aria-live":"polite"});
  refs.ciclo={salida,rango,jugar,pasos,detalle};
  sec.appendChild(h("p",null,"Recorrido de un ciclo real de trabajo, relleno con lo que quedó escrito en ciclos.jsonl. Elige un ciclo y pulsa «Reproducir», o avanza paso a paso."));
  sec.appendChild(h("div",{class:"fila"},h("label",null,"Ciclo: "),rango,salida));
  sec.appendChild(h("div",{class:"fila"},jugar,
    h("button",{class:"boton",type:"button",onclick:()=>{parar();UI.paso=Math.max(0,UI.paso-1);pintarCiclo();}},"Paso anterior"),
    h("button",{class:"boton",type:"button",onclick:()=>{parar();UI.paso=Math.min(5,UI.paso+1);pintarCiclo();}},"Paso siguiente"),
    h("label",null,"Velocidad: "),veloc));
  if(window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches)sec.appendChild(h("p",{class:"nota"},"Tu sistema pide reducir el movimiento: aquí no hay transiciones, solo cambia el paso resaltado."));
  sec.appendChild(h("ol",{class:"pasos"},pasos));
  sec.appendChild(detalle);
  pintarCiclo();
}

/* ---------- 4. Tareas ---------- */
function rTareas(sec){
  const d=D.derivado;
  if(!d.tareas.length){sec.appendChild(vacio("tareas"));return;}
  const tbody=h("tbody"),cuenta=h("p",{class:"nota"}),cont=h("div",{class:"panel"});
  function pintarCodigo(){
    vaciar(cont);const t=d.tareas.find(x=>x.id===UI.codigo);
    if(!t){cont.hidden=true;return;}
    cont.hidden=false;
    anadir(cont,h("h3",null,"Código adoptado de ",h("code",null,t.id)),resaltar(t.codigo),h("button",{class:"boton peq",type:"button",onclick:()=>{UI.codigo=null;pintarCodigo();}},"Cerrar"));
  }
  function pintarTabla(){
    vaciar(tbody);const q=UI.busca.trim().toLowerCase();
    const filas=d.tareas.filter(t=>(UI.estado==="todas"||t.estado===UI.estado)&&(!q||t.id.toLowerCase().includes(q)));
    filas.forEach(t=>tbody.appendChild(h("tr",null,h("td",null,h("code",null,t.id)),h("td",null,chipEstado(t.estado)),h("td",null,num(t.ciclos_intentada)),
      h("td",null,t.ultimo_estado?chipEstado(t.ultimo_estado):SD),
      h("td",null,t.codigo!==null?h("button",{class:"boton peq",type:"button",onclick:()=>{UI.codigo=t.id;pintarCodigo();}},"Ver código"):"sin código adoptado"))));
    cuenta.textContent="Se muestran "+filas.length+" de "+d.tareas.length+" tareas.";
  }
  const filtro=h("select",{"aria-label":"Filtrar por estado",onchange:e=>{UI.estado=e.target.value;pintarTabla();}},[["todas","Todas"],["adoptada","Adoptadas"],["pendiente","Pendientes"]].map(([v,t])=>h("option",{value:v,selected:UI.estado===v},t)));
  const busca=h("input",{type:"search",placeholder:"Buscar por nombre",value:UI.busca,"aria-label":"Buscar tarea por nombre",oninput:e=>{UI.busca=e.target.value;pintarTabla();}});
  sec.appendChild(h("p",null,"Tareas que aparecen en los datos (las que Tierra intentó o ya tenía superadas). La columna «grupo» no se muestra porque los datos no la contienen."));
  sec.appendChild(h("div",{class:"fila"},h("label",null,"Estado: "),filtro,busca));
  sec.appendChild(tabla0(tbody));
  sec.appendChild(cuenta);sec.appendChild(cont);
  pintarTabla();pintarCodigo();
  sec.appendChild(h("h2",null,"Las pendientes, ciclo a ciclo"));
  const pend=d.pendientes||[];
  if(!pend.length){sec.appendChild(h("p",null,d.pendientes===null?"Sin adoptadas.json no se sabe qué tareas están pendientes.":"No hay tareas pendientes."));return;}
  sec.appendChild(h("p",{class:"leyenda"},"Cada casilla es un ciclo, de izquierda (más antiguo) a derecha. ",chip("R resuelta","ok")," ",chip("P parcial","pend")," ",chip("F fallida","mal")," ",chip("- no se intentó en ese ciclo")," ",chip("? estado sin dato")));
  pend.forEach(id=>{
    const cad=d.historial_pendientes[id]||"",cu=l=>cad.split(l).length-1,des=D.ciclos.desplazamiento;
    sec.appendChild(h("div",{class:"panel"},h("strong",null,id),h("span",{class:"nota"},"  parcial en "+cu("P")+" ciclos, fallida en "+cu("F")+", resuelta pero no adoptada en "+cu("R")+" (de "+cad.length+" leídos)"),
      h("div",{class:"tira",role:"img","aria-label":id+": "+cu("P")+" ciclos parcial, "+cu("F")+" fallida, "+cu("R")+" resuelta sin adoptar"},
        Array.from(cad).map((l,i)=>h("span",{class:"celda "+(l==="-"?"n":l==="?"?"q":l),title:"Ciclo "+(des+i+1)+": "+(l==="R"?"resuelta":l==="P"?"parcial":l==="F"?"fallida":l==="-"?"no se intentó":SD)},l)))));
  });
}
function tabla0(tbody){return h("div",{class:"tabla-scroll"},h("table",null,h("thead",null,h("tr",null,["Tarea","Estado","Veces intentada (ciclos leídos)","Último estado registrado","Código"].map(x=>h("th",{scope:"col"},x)))),tbody));}

/* ---------- 5. El Libro ---------- */
function rLibro(sec){
  const L=D.libro,d=D.derivado;
  if(!L.existe||!L.fichas.length){sec.appendChild(vacio("libro"));return;}
  sec.appendChild(h("div",{class:"tarjetas"},
    h("div",{class:"tarjeta"},h("h3",null,"Fichas por estado"),h("p",null,Object.entries(d.fichas_por_estado).map(([k,v])=>[chip(k+": "+v,claseEstado(k))," "]))),
    h("div",{class:"tarjeta"},h("h3",null,"Fichas por procedencia"),h("p",null,Object.entries(d.fichas_por_procedencia).map(([k,v])=>[chip(k+": "+v)," "])),h("p",{class:"nota"},"Agrupadas por lo que va antes del último «:» de la procedencia."))));
  const tbody=h("tbody"),cont=h("div",{class:"panel"}),cuenta=h("p",{class:"nota"});
  function pintarFicha(){
    vaciar(cont);const f=L.fichas.find(x=>x.id===UI.ficha);
    if(!f){cont.hidden=true;return;}cont.hidden=false;
    anadir(cont,h("h3",null,nv(f.titulo)),h("p",{class:"nota"},"id: "+nv(f.id)+" · licencia: "+nv(f.licencia)+" · procedencia: "+nv(f.procedencia)),
      h("h3",null,"Texto"),h("p",{style:"white-space:pre-wrap"},nv(f.texto)),h("h3",null,"Ejemplo"),resaltar(f.ejemplo),h("h3",null,"Prueba"),resaltar(f.prueba),
      h("button",{class:"boton peq",type:"button",onclick:()=>{UI.ficha=null;pintarFicha();}},"Cerrar"));
  }
  function pintarLista(){
    vaciar(tbody);const q=UI.buscaFicha.trim().toLowerCase();
    const fs=L.fichas.filter(f=>!q||((f.titulo||"")+" "+(f.tema||"")).toLowerCase().includes(q));
    fs.forEach(f=>tbody.appendChild(h("tr",null,h("td",null,nv(f.titulo)),h("td",null,nv(f.tema)),h("td",null,chipEstado(f.estado)),h("td",null,nv(f.procedencia)),
      h("td",null,h("button",{class:"boton peq",type:"button",onclick:()=>{UI.ficha=f.id;pintarFicha();}},"Ver ficha")))));
    cuenta.textContent="Se muestran "+fs.length+" de "+L.fichas.length+" fichas.";
  }
  sec.appendChild(h("div",{class:"fila"},h("input",{type:"search",placeholder:"Buscar por título o tema",value:UI.buscaFicha,"aria-label":"Buscar ficha",oninput:e=>{UI.buscaFicha=e.target.value;pintarLista();}})));
  sec.appendChild(h("div",{class:"tabla-scroll"},h("table",null,h("thead",null,h("tr",null,["Título","Tema","Estado","Procedencia",""].map(x=>h("th",{scope:"col"},x)))),tbody)));
  sec.appendChild(cuenta);sec.appendChild(cont);
  pintarLista();pintarFicha();
}

/* ---------- 6. Línea de tiempo ---------- */
function bonito(max,n){const paso=Math.max(1,Math.ceil(max/n));return{paso,tope:paso*Math.ceil(max/paso)||paso};}
function ticksX(n){if(n<=1)return[0];const k=Math.min(6,n),r=new Set();for(let j=0;j<k;j++)r.add(Math.round(j*(n-1)/(k-1)));return[...r];}
function ejes(svg,W,H,m,n,top,etiquetaY,cs,des){
  const iw=W-m.l-m.r,ih=H-m.t-m.b,X=i=>m.l+(n<=1?iw/2:i*iw/(n-1)),Y=v=>m.t+ih-v/top.tope*ih;
  for(let v=0;v<=top.tope;v+=top.paso){svg.appendChild(s("line",{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),class:"g-eje",opacity:v===0?"1":"0.45"}));svg.appendChild(s("text",{x:m.l-8,y:Y(v)+4,"text-anchor":"end",class:"g-txt"},v));}
  ticksX(n).forEach(i=>{svg.appendChild(s("text",{x:X(i),y:H-m.b+18,"text-anchor":"middle",class:"g-txt"},String(des+i+1)));});
  svg.appendChild(s("text",{x:m.l+iw/2,y:H-m.b+36,"text-anchor":"middle",class:"g-tit"},"Ciclo de trabajo (orden de registro)"));
  svg.appendChild(s("text",{x:14,y:m.t+ih/2,"text-anchor":"middle",class:"g-tit",transform:"rotate(-90 14 "+(m.t+ih/2)+")"},etiquetaY));
  if(cs.length&&cs[0].momento)svg.appendChild(s("text",{x:m.l,y:H-m.b+52,"text-anchor":"start",class:"g-txt"},fechaCorta(cs[0].momento)));
  if(cs.length>1&&cs[n-1].momento)svg.appendChild(s("text",{x:W-m.r,y:H-m.b+52,"text-anchor":"end",class:"g-txt"},fechaCorta(cs[n-1].momento)));
  return{X,Y,iw,ih};
}
function graficaAdoptadas(){
  const serie=D.derivado.serie_adoptadas,n=serie.length,cs=D.ciclos.lista,des=D.ciclos.desplazamiento;
  const W=900,H=340,m={l:58,r:24,t:26,b:62},top=bonito(Math.max(0,...serie),5);
  const svg=s("svg",{viewBox:"0 0 "+W+" "+H,class:"grafica",role:"img","aria-label":"Tareas adoptadas acumuladas: de "+serie[0]+" en el primer ciclo leído a "+serie[n-1]+" en el último"});
  const e=ejes(svg,W,H,m,n,top,"Tareas adoptadas (acumuladas)",cs,des);
  svg.appendChild(s("polyline",{points:serie.map((v,i)=>e.X(i)+","+e.Y(v)).join(" "),class:"g-linea"}));
  if(n<=80)serie.forEach((v,i)=>svg.appendChild(s("circle",{cx:e.X(i),cy:e.Y(v),r:3,class:"g-ok"})));
  const a=D.derivado.atasco;
  if(a){const x=e.X(a.desde),izq=x>W*0.6;
    svg.appendChild(s("line",{x1:x,x2:x,y1:m.t-8,y2:H-m.b,class:"g-nota"}));
    svg.appendChild(s("text",{x:izq?x-6:x+6,y:m.t+6,"text-anchor":izq?"end":"start",class:"g-nota-txt"},"Desde aquí: mismas pendientes en "+a.ciclos+" ciclos"));}
  return h("figure",{style:"margin:0"},svg,h("figcaption",{class:"nota"},"Tareas adoptadas acumuladas tras cada ciclo leído: "+serie[0]+" en el primero y "+serie[n-1]+" en el último."+(D.ciclos.recortado?" La cuenta parte de las tareas que ya estaban superadas al empezar los ciclos leídos.":"")));
}
function graficaResumen(){
  const cs=D.ciclos.lista,n=cs.length,des=D.ciclos.desplazamiento;
  const tot=cs.map(c=>c.resumen?(+c.resumen.resuelta||0)+(+c.resumen.parcial||0)+(+c.resumen.fallida||0):0);
  const W=900,H=340,m={l:58,r:24,t:26,b:62},top=bonito(Math.max(0,...tot),5);
  const svg=s("svg",{viewBox:"0 0 "+W+" "+H,class:"grafica",role:"img","aria-label":"Resumen de cada ciclo: tareas resueltas, parciales y fallidas"});
  const e=ejes(svg,W,H,m,n,top,"Tareas intentadas en el ciclo",cs,des);
  const bw=Math.max(0.8,(W-m.l-m.r)/Math.max(n,1)*0.8);
  cs.forEach((c,i)=>{if(!c.resumen)return;let base=0;
    [["resuelta","g-ok"],["parcial","g-pend"],["fallida","g-mal"]].forEach(([k,cl])=>{const v=+c.resumen[k]||0;if(!v)return;
      const r=s("rect",{x:e.X(i)-bw/2,y:e.Y(base+v),width:bw,height:e.Y(base)-e.Y(base+v),class:cl});
      if(n<=300)r.appendChild(s("title",null,"Ciclo "+(des+i+1)+": "+k+" "+v));svg.appendChild(r);base+=v;});});
  return h("figure",{style:"margin:0"},svg,h("figcaption",{class:"leyenda"},h("span",{class:"punto ok"}),"resuelta  ",h("span",{class:"punto pend"}),"parcial  ",h("span",{class:"punto mal"}),"fallida. Los ciclos sin campo «resumen» quedan en blanco."));
}
function rTiempo(sec){
  if(!D.ciclos.lista.length){sec.appendChild(vacio("tiempo"));return;}
  sec.appendChild(h("h2",null,"Tareas adoptadas a lo largo de los ciclos"));sec.appendChild(graficaAdoptadas());
  sec.appendChild(h("h2",null,"Resultado de cada ciclo"));sec.appendChild(graficaResumen());
}

/* ---------- 7. Cómo se lee esto ---------- */
function rGlosario(sec){
  const G=[["Latido","Un pulso del reloj del motor. Tierra no trabaja en todos los latidos: solo cuando hay calma. motor.json guarda el total de latidos."],
   ["Ciclo","Una pasada completa del trabajo de Tierra sobre las tareas pendientes: analista, controladora, lectora, programadora, adopción e informe. Cada ciclo deja una línea en ciclos.jsonl."],
   ["Ficha","Una entrada del Libro: título, tema, texto, ejemplo de código, prueba, procedencia, licencia y estado (por ejemplo, «verificado»)."],
   ["Adoptar","Guardar una solución como parte de lo que Tierra sabe hacer. Solo ocurre si la solución pasa las pruebas y no empeora ninguna tarea ya adoptada."],
   ["Autoridad","La capa por la que pasan las acciones: ninguna es irreversible y las zonas protegidas se bloquean."],
   ["Reversa","La forma de deshacer una acción. Cada acción se ejecuta junto a su manera de deshacerla."],
   ["Parcial","La solución pasó las pruebas visibles pero no las ocultas: funciona en los ejemplos que se le mostraron, pero no generaliza."],
   ["Fallida","No se obtuvo ninguna solución que pasara ni siquiera las pruebas visibles (o el modelo no respondió)."],
   ["Omitida","Tarea ya superada en ciclos anteriores: en este ciclo no se vuelve a intentar."]];
  sec.appendChild(h("h2",null,"Glosario"));
  sec.appendChild(h("dl",null,G.map(([t,x])=>[h("dt",null,t),h("dd",null,x)])));
  sec.appendChild(h("h2",null,"Qué NO demuestra este visor"));
  sec.appendChild(h("div",{class:"aviso info"},h("ul",null,
   h("li",null,"El modelo que razona es pequeño (Qwen2.5-3B, local): sus aciertos no dicen nada sobre modelos grandes."),
   h("li",null,"Tierra solo trabaja con un banco cerrado de tareas de programación: resolverlas no demuestra capacidad general."),
   h("li",null,"No hay entradas reales del exterior: nadie le plantea problemas nuevos mientras trabaja."),
   h("li",null,"Las tareas que no resolvió se repiten idénticas ciclo tras ciclo: eso también es un resultado real."),
   h("li",null,"Este visor solo muestra lo que está escrito en .mente. Si un dato no se guarda (como los fallos de ciclo), aparece como «sin dato»."))));
}

/* ---------- control general ---------- */
const RENDER={resumen:rResumen,palacio:rPalacio,ciclo:rCiclo,tareas:rTareas,libro:rLibro,tiempo:rTiempo,glosario:rGlosario};
function render(id){const sec=document.getElementById("panel-"+id);vaciar(sec);if(D)RENDER[id](sec);sucias.delete(id);}
function irA(id,enfocar){
  UI.pestana=id;if(id!=="ciclo")parar();
  PESTANAS.forEach(([p])=>{const t=document.getElementById("tab-"+p);t.setAttribute("aria-selected",String(p===id));t.tabIndex=p===id?0:-1;document.getElementById("panel-"+p).hidden=p!==id;});
  if(sucias.has(id))render(id);
  if(enfocar)document.getElementById("tab-"+id).focus();
}
function conexion(texto){document.getElementById("estado").textContent=texto;}
function alRecibir(){
  PESTANAS.forEach(([p])=>sucias.add(p));render(UI.pestana);
  if(document.querySelector('meta[name="modo"]').content==="servir")conexion("En vivo · actualizado a las "+new Date().toLocaleTimeString("es")+" (cada 3 s)");
  else conexion("Foto de los datos tomada el "+fecha(D.generado));
}
async function sondear(){
  if(document.hidden)return;
  try{const r=await fetch("/datos.json",{cache:"no-store"});if(!r.ok)throw new Error(String(r.status));
    const texto=await r.text();
    if(texto!==UI.ultimo){UI.ultimo=texto;D=JSON.parse(texto);alRecibir();}
    else conexion("En vivo · sin cambios, comprobado a las "+new Date().toLocaleTimeString("es"));
  }catch(e){conexion("Sin conexión con el servidor local; se reintentará.");}
}
function alternarPres(){UI.pres=!UI.pres;document.body.classList.toggle("presentacion",UI.pres);const b=document.getElementById("btn-pres");b.setAttribute("aria-pressed",String(UI.pres));b.textContent=UI.pres?"Salir de presentación (Esc)":"Modo presentación";}
function aplicarTema(t){document.documentElement.setAttribute("data-theme",t);const b=document.getElementById("btn-tema");b.setAttribute("aria-pressed",String(t==="light"));b.textContent=t==="light"?"Tema oscuro":"Tema claro";try{localStorage.setItem("visor-tema",t);}catch(e){}}
function iniciar(){
  const tabs=document.getElementById("pestanas"),main=document.getElementById("contenido");
  PESTANAS.forEach(([id,t])=>{
    tabs.appendChild(h("button",{role:"tab",type:"button",id:"tab-"+id,"aria-controls":"panel-"+id,"aria-selected":"false",tabindex:"-1",onclick:()=>irA(id,false)},t));
    main.appendChild(h("section",{role:"tabpanel",id:"panel-"+id,"aria-labelledby":"tab-"+id,hidden:true}));
  });
  let tema="dark";try{tema=localStorage.getItem("visor-tema")||"dark";}catch(e){}
  aplicarTema(tema==="light"?"light":"dark");
  document.getElementById("btn-tema").addEventListener("click",()=>aplicarTema(document.documentElement.getAttribute("data-theme")==="light"?"dark":"light"));
  document.getElementById("btn-pres").addEventListener("click",alternarPres);
  document.addEventListener("keydown",e=>{
    const t=e.target,tag=t&&t.tagName;if(tag==="INPUT"||tag==="SELECT"||tag==="TEXTAREA")return;
    if(e.key==="Escape"&&UI.pres){alternarPres();return;}
    const enTab=!!(t&&t.getAttribute&&t.getAttribute("role")==="tab");if(!(enTab||UI.pres))return;
    const ids=PESTANAS.map(p=>p[0]);let i=ids.indexOf(UI.pestana);
    if(e.key==="ArrowRight")i=(i+1)%ids.length;else if(e.key==="ArrowLeft")i=(i-1+ids.length)%ids.length;else if(e.key==="Home")i=0;else if(e.key==="End")i=ids.length-1;else return;
    e.preventDefault();irA(ids[i],enTab);
  });
  irA("resumen",false);
  if(document.querySelector('meta[name="modo"]').content==="servir"){sondear();setInterval(sondear,3000);}
  else{try{D=JSON.parse(document.getElementById("datos-incrustados").textContent);}catch(e){D=null;}
    if(D)alRecibir();else conexion("No se pudieron leer los datos incrustados.");}
}
iniciar();
})();
</script>
</body>
</html>
"""