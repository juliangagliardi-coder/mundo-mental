// Motor de dibujo (WebGL 1, sin dependencias). Todo es aditivo y sin profundidad: una nube de luz.
//
// - Puntos de neón: disco de borde nítido con el centro blanco y un halo corto, no una mancha que se difumina.
// - Cada neurona de función tiene su propio ritmo de luz (sale del flujo de control de su código), su matiz, su
//   tamaño (según la longitud del código) y sus dendritas.
// - Las conexiones son cintas de ancho real con bordes suaves, no líneas de un píxel.
// - Nada se mueve por adorno: lo único que viaja son impulsos, siempre de una neurona a otra, por la curva exacta de
//   su conexión, acelerando y frenando con suavidad y apareciendo y apagándose sin saltos. Cada impulso es una
//   llamada real (medida, o un paso real de un suceso).
// - Todas las líneas son algo real: llamadas entre funciones, el hilo de cada módulo por sus funciones en el orden
//   del archivo y cada recuerdo unido a la función de la que habla.

import { bezier } from "./cerebro.js";

// ---- trozos de GLSL compartidos

// Avance de un impulso por su curva: arranca y llega despacio (pasa por las neuronas en vez de chocar con ellas).
const GLSL_AVANCE = `
float avance(float p) { float t = clamp(p, 0.0, 1.0); return mix(t, t * t * (3.0 - 2.0 * t), 0.7); }
float envolvente(float p) { return step(0.0, p) * step(p, 1.0) * smoothstep(0.0, 0.14, p) * (1.0 - smoothstep(0.82, 1.0, p)); }`;

// Ritmo de luz de una neurona: 16 pulsos (0..15) empaquetados de seis en seis en tres floats.
const GLSL_RITMO = `
float pulsoDe(vec3 r, float k) {
  float f = k < 6.0 ? r.x : (k < 12.0 ? r.y : r.z);
  float j = k < 6.0 ? k : (k < 12.0 ? k - 6.0 : k - 12.0);
  return mod(floor(f / pow(16.0, j) + 0.001), 16.0) / 15.0;
}
float ritmo(vec3 r, vec4 forma, float t) {
  float x = fract(t / forma.x + forma.y) * 16.0;
  float k = floor(x);
  return mix(pulsoDe(r, k), pulsoDe(r, mod(k + 1.0, 16.0)), smoothstep(0.0, 1.0, fract(x)));
}`;

const VS_SUPERFICIE = `
attribute vec3 aPos; attribute vec3 aNrm; attribute vec3 aLuz; attribute vec4 aDat;
uniform mat4 uMVP; uniform mat3 uRot; uniform float uTime, uEscala, uGanancia, uRim, uAlarma, uTamano;
uniform float uAct[9]; uniform vec4 uOnda[3]; uniform vec3 uTinte[9];
varying vec4 vColor; varying float vTam;
void main() {
  vec4 clip = uMVP * vec4(aPos, 1.0);
  gl_Position = clip;
  int region = int(aDat.y + 0.5);
  float act = uAct[region];
  float cara = (uRot * aNrm).z;
  float rim = pow(1.0 - abs(cara), 1.5);
  float frente = smoothstep(-0.35, 0.45, cara);
  // Contorno con la normal geométrica; relieve de los giros con una luz direccional sobre la normal plegada.
  float dif = clamp(dot(uRot * aLuz, vec3(-0.38, 0.52, 0.76)), 0.0, 1.0);
  float luz = mix(1.0, (0.08 + 1.0 * dif) * (0.35 + 0.65 * frente) + 0.42 * rim, uRim);
  float b = aDat.x * luz * (0.50 + 1.10 * act);
  float onda = 0.0;
  for (int i = 0; i < 3; i++) {
    float tt = uTime - uOnda[i].w;
    float q = (distance(aPos, uOnda[i].xyz) - tt * 0.9) / 0.07;
    onda += step(0.0, tt) * exp(-q * q) * exp(-tt * 1.0);
  }
  b += onda * (0.45 + aDat.x);
  vec3 col = mix(uTinte[region] * 0.55, uTinte[region], clamp(0.25 + 0.65 * rim + 0.5 * act, 0.0, 1.0));
  col = mix(col, vec3(0.80, 0.97, 1.0), clamp(onda, 0.0, 1.0));
  col = mix(col, vec3(1.0, 0.16, 0.34), uAlarma * 0.65);
  vColor = vec4(col, b * uGanancia);
  float tam = max(1.5, aDat.z * uEscala * uTamano / clip.w);
  gl_PointSize = tam; vTam = tam;
}`;

const FS_NEON = `
precision mediump float;
varying vec4 vColor; varying float vTam;
void main() {
  float r = length(gl_PointCoord - 0.5) * 2.0;
  float aa = 1.6 / vTam;
  float disco = 1.0 - smoothstep(0.62 - aa, 0.62 + aa, r);
  float centro = 1.0 - smoothstep(0.0, 0.40, r);
  float halo = (1.0 - smoothstep(0.62, 1.0, r)) * 0.16;
  float a = disco + halo * (1.0 - disco);
  vec3 col = mix(vColor.rgb, vec3(1.0), centro * 0.5 * disco);
  gl_FragColor = vec4(col * vColor.a * a, vColor.a * a * 0.6);
}`;

const FS_LINEA = `
precision mediump float;
varying vec4 vColor;
void main() { gl_FragColor = vec4(vColor.rgb * vColor.a, vColor.a * 0.55); }`;

// Cintas: segmentos con ancho en píxeles (perpendiculares en pantalla) y borde suave.
// uModo 1: conexión real (crece desde quien llama al nacer, se retira al morir).
// uModo 2: estela de un impulso (más ancha cerca de la cabeza, se afina hacia atrás).
const VS_CINTA = `
attribute vec3 aA; attribute vec3 aB; attribute vec2 aExtLado; attribute vec2 aT; attribute vec3 aPar; attribute vec3 aCol;
uniform mat4 uMVP; uniform vec2 uRes; uniform float uAncho, uTime; uniform mediump float uModo; uniform float uAct[9];
varying float vT, vLado, vX, vY, vAct; varying vec3 vCol;
${GLSL_AVANCE}
void main() {
  vec4 ca = uMVP * vec4(aA, 1.0), cb = uMVP * vec4(aB, 1.0);
  vec2 sa = ca.xy / max(ca.w, 0.001) * uRes, sb = cb.xy / max(cb.w, 0.001) * uRes;
  vec2 d = sb - sa;
  float l = length(d);
  vec2 dir = l > 0.0001 ? d / l : vec2(1.0, 0.0);
  vec2 perp = vec2(-dir.y, dir.x);
  vec4 c = aExtLado.x < 0.5 ? ca : cb;
  vT = aExtLado.x < 0.5 ? aT.x : aT.y;
  vLado = aExtLado.y;
  vCol = aCol;
  float ancho = uAncho;
  if (uModo < 1.5) {
    vAct = uAct[int(aPar.z + 0.5)];
    vX = aPar.x > 0.0 ? (uTime - aPar.x) * 1.3 : 10.0;
    vY = aPar.y > 0.0 ? (uTime - aPar.y) * 1.6 : -1.0;
  } else {
    float p = (uTime - aPar.x) * aPar.y;
    vX = avance(p);
    vY = envolvente(p);
    vAct = 1.0;
    float detras = vX - vT;
    ancho *= detras >= 0.0 ? 0.35 + 0.95 * exp(-detras * 5.0) : 0.35;
    if (vY <= 0.0001) ancho = 0.0; // ranura inactiva: triángulos sin área, ningún píxel
  }
  c.xy += perp * vLado * ancho / uRes * c.w;
  gl_Position = c;
}`;

const FS_CINTA = `
precision mediump float;
uniform float uGanancia; uniform mediump float uModo;
varying float vT, vLado, vX, vY, vAct; varying vec3 vCol;
void main() {
  float perfil = 1.0 - smoothstep(0.25, 1.0, abs(vLado));
  float b;
  vec3 col = vCol;
  if (uModo < 1.5) {
    if (vT > vX) discard;                    // todavía creciendo
    if (vY > 0.0 && vT > 1.0 - vY) discard;  // retirándose
    float frente = vX < 1.6 ? exp(-(vX - vT) * 10.0) : 0.0;
    b = 0.26 + 0.30 * vAct + frente * 1.4;
    col = mix(col, vec3(0.9, 1.0, 1.0), frente);
  } else {
    float detras = vX - vT;
    float estela = detras >= 0.0 ? exp(-detras * 4.5) : 0.0;
    b = estela * vY * 1.9;
    col = mix(col, vec3(0.92, 1.0, 1.0), estela * 0.6);
  }
  b *= perfil * uGanancia;
  gl_FragColor = vec4(col * b, b * 0.5);
}`;

// Cabeza de un impulso: un punto de neón que recorre la Bézier con el mismo avance y la misma envolvente que su estela.
const VS_CABEZA = `
attribute vec3 aP0; attribute vec3 aP1; attribute vec3 aP2; attribute vec3 aP3; attribute vec4 aPar; attribute vec3 aCol;
uniform mat4 uMVP; uniform float uTime, uEscala, uGanancia;
varying vec4 vColor; varying float vTam;
${GLSL_AVANCE}
void main() {
  float p = (uTime - aPar.x) * aPar.y;
  float env = envolvente(p);
  float t = avance(p);
  float u = 1.0 - t;
  vec3 pos = u * u * u * aP0 + 3.0 * u * u * t * aP1 + 3.0 * u * t * t * aP2 + t * t * t * aP3;
  vec4 clip = uMVP * vec4(pos, 1.0);
  gl_Position = clip;
  vColor = vec4(aCol, env * uGanancia * 1.6);
  float tam = env > 0.001 ? max(3.0, aPar.w * uEscala / clip.w) * (0.75 + 0.25 * env) : 0.0;
  gl_PointSize = tam; vTam = max(tam, 1.0);
}`;

// Dendritas: líneas finas que se apagan hacia la punta, laten con el ritmo de su neurona, se encienden cuando dispara
// y crecen desde el cuerpo cuando la neurona nace.
const VS_DENDRITA = `
attribute vec3 aPos; attribute float aT; attribute vec3 aRitmo; attribute vec4 aForma; attribute vec2 aVida; attribute float aFuego;
uniform mat4 uMVP; uniform float uTime, uGanancia; uniform float uAct[9];
varying vec4 vColor; varying float vCorte;
${GLSL_RITMO}
void main() {
  gl_Position = uMVP * vec4(aPos, 1.0);
  float v = ritmo(aRitmo, aForma, uTime);
  float desde = uTime - aFuego;
  float fuego = smoothstep(0.0, 0.12, desde) * exp(-max(desde - 0.12, 0.0) * 2.0) * step(0.0, desde);
  float act = uAct[int(aForma.w + 0.5)];
  float b = (0.10 + 0.20 * v + 0.10 * act) * (1.0 - aT * 0.75) + fuego * (1.0 - aT * 0.5) * 1.2;
  vCorte = 0.0;
  if (aVida.x > 0.0) vCorte = aT - clamp((uTime - aVida.x - 0.4) / 1.4, 0.0, 1.0);   // crece al nacer
  if (aVida.y > 0.0) b *= 1.0 - clamp((uTime - aVida.y) / 1.0, 0.0, 1.0);
  vec3 col = mix(vec3(0.30, 0.50, 1.0), vec3(0.30, 0.92, 1.0), aForma.z);
  vColor = vec4(mix(col, vec3(0.9, 1.0, 1.0), clamp(fuego, 0.0, 1.0) * 0.6), b * uGanancia);
}`;

const FS_DENDRITA = `
precision mediump float;
varying vec4 vColor; varying float vCorte;
void main() {
  if (vCorte > 0.0) discard;
  gl_FragColor = vec4(vColor.rgb * vColor.a, vColor.a * 0.55);
}`;

// Neuronas con nombre: núcleo nítido, matiz y ritmo propios. Sin anillos: el estado se lee por color y brillo.
const VS_SOMA = `
attribute vec3 aPos; attribute vec4 aInfo; attribute vec3 aRitmo; attribute vec4 aForma; attribute vec2 aDin; attribute vec2 aVida;
uniform mat4 uMVP; uniform float uTime, uEscala, uGanancia; uniform float uAct[9];
varying vec4 vColor; varying float vTam, vNucleo, vBrillo;
${GLSL_RITMO}
void main() {
  vec4 clip = uMVP * vec4(aPos, 1.0);
  gl_Position = clip;
  float tipo = aInfo.y, estado = aDin.y;
  float desde = uTime - aDin.x;
  float fuego = step(0.0, desde) * smoothstep(0.0, 0.12, desde) * exp(-max(desde - 0.12, 0.0) * 2.0);
  float act = uAct[int(aInfo.w + 0.5)];
  float v = ritmo(aRitmo, aForma, uTime);
  vec3 col = tipo < 0.5 ? mix(vec3(0.28, 0.46, 1.0), vec3(0.26, 0.88, 1.0), aForma.z)
                        : (tipo < 1.5 ? vec3(0.35, 0.95, 1.0) : vec3(0.48, 0.42, 1.0));
  float b = (0.50 + 0.60 * v) * (0.85 + 0.30 * act);
  float tam = aInfo.x;
  if (tipo > 0.5) b *= 0.55;                                                        // recuerdo: discreto
  if (estado > 0.5 && estado < 1.5) { col = mix(col, vec3(0.30, 0.90, 1.0), 0.5); b += 0.10; }   // optimizable
  if (estado > 1.5 && estado < 2.5) { col = vec3(0.95, 1.0, 1.0); b = 1.25 + 0.35 * sin(uTime * 2.4); tam *= 1.25; } // en reforma
  if (estado > 2.5 && estado < 3.5) { col = vec3(0.55, 1.0, 0.90); b += 0.30; }    // optimizada
  if (estado > 3.5 && estado < 4.5) { col = vec3(0.52, 0.40, 1.0); b *= 0.85; }    // rechazada
  if (estado > 4.5) { col = vec3(1.0); b = 1.6; tam *= 1.3; }                      // seleccionada
  float vida = 1.0;
  if (aVida.x > 0.0) {                                                              // nace: crece y se enciende
    float p = clamp((uTime - aVida.x) / 1.2, 0.0, 1.0);
    vida = smoothstep(0.0, 1.0, p);
    b += (1.0 - p) * 1.2 * vida;
  }
  if (aVida.y > 0.0) vida *= 1.0 - smoothstep(0.0, 1.2, uTime - aVida.y);          // muere: se apaga
  b += fuego * 1.6;
  col = mix(col, vec3(1.0), clamp(fuego, 0.0, 1.0) * 0.65);
  float nucleo = max(2.4, tam * uEscala / clip.w * 0.55) * (1.0 + 0.35 * fuego);
  float px = nucleo * (3.2 + 1.6 * fuego);
  gl_PointSize = (aVida.x > 0.0 && uTime < aVida.x) ? 0.0 : px * max(vida, 0.001);
  vTam = px;
  vNucleo = nucleo / px;
  vBrillo = fuego;
  vColor = vec4(col, b * uGanancia * vida);
}`;

const FS_SOMA = `
precision mediump float;
varying vec4 vColor; varying float vTam, vNucleo, vBrillo;
void main() {
  float r = length(gl_PointCoord - 0.5) * 2.0;
  float aa = 1.8 / vTam;
  float disco = 1.0 - smoothstep(vNucleo - aa, vNucleo + aa, r);
  float centro = 1.0 - smoothstep(0.0, vNucleo * 0.7, r);
  float halo = exp(-max(0.0, r - vNucleo) * (12.0 - 7.0 * vBrillo)) * (0.28 + 0.35 * vBrillo);
  float a = max(disco, halo * (1.0 - smoothstep(0.85, 1.0, r)));
  vec3 col = mix(vColor.rgb, vec3(1.0), centro * 0.7);
  gl_FragColor = vec4(col * vColor.a * a, min(1.0, vColor.a * a * 0.7));
}`;

const SEG_FIBRA = 12;      // segmentos por fibra anatómica o conexión
const SEG_COMETA = 16;     // segmentos por impulso
const MAX_COMETAS = 512;  // impulsos simultáneos posibles (los inactivos no cuestan píxeles)
const F_CINTA = 16;        // cinta: A3, B3, extremo+lado 2, tA+tB 2, par3, col3
const F_CABEZA = 19;       // p0..p3 (12), par4, col3
const F_SOMA = 14;         // pos3, info4, ritmo3, forma4
const F_DENDRITA = 13;     // pos3, t, ritmo3, forma4, vida2

// Tinte de cada sistema (todos azules, pero distinguibles): así se lee qué lóbulo es qué. El 8 es el polvo lejano.
const TINTES = new Float32Array([
  0.30, 0.88, 1.00,   // modelo: cian
  0.22, 0.62, 1.00,   // corazón: azul
  0.36, 0.52, 1.00,   // evaluador: índigo
  0.20, 0.78, 0.96,   // escáner: turquesa
  0.44, 0.50, 1.00,   // memoria: azul violáceo
  0.24, 0.70, 0.92,   // autoridad
  0.30, 0.60, 0.96,   // daemon
  0.60, 0.82, 1.00,   // guardián
  0.30, 0.55, 1.00,   // polvo
]);

export const CALIDADES = [
  { nombre: "alta", res: 1.0, frac: 1.0 },
  { nombre: "media", res: 0.85, frac: 0.8 },
  { nombre: "baja", res: 0.7, frac: 0.6 },
  { nombre: "mínima", res: 0.55, frac: 0.42 },
];

// Ritmo (16 valores de 0 a 15) → tres floats de seis pulsos cada uno (base 16; caben exactos en 24 bits).
function empaquetarRitmo(ritmo) {
  const r = ritmo && ritmo.length === 16 ? ritmo : new Array(16).fill(0);
  const grupo = (desde, cuantos) => { let v = 0; for (let j = cuantos - 1; j >= 0; j--) v = v * 16 + Math.max(0, Math.min(15, r[desde + j] | 0)); return v; };
  return [grupo(0, 6), grupo(6, 6), grupo(12, 4)];
}

export class Render {
  constructor(canvas) {
    this.canvas = canvas;
    const gl = canvas.getContext("webgl", { alpha: true, antialias: false, depth: false, stencil: false, premultipliedAlpha: true, powerPreference: "high-performance" });
    if (!gl) throw new Error("Este navegador no tiene WebGL");
    this.gl = gl;
    this.indices32 = !!gl.getExtension("OES_element_index_uint");
    this.mvp = new Float32Array(16);
    this.rot = new Float32Array(9);
    this.act = new Float32Array(9).fill(0.2);
    this.act[8] = 0.25;
    this.ondas = new Float32Array(12);
    for (let i = 0; i < 3; i++) this.ondas[i * 4 + 3] = -1000;
    this._onda = 0;
    this.alarma = 0;
    this.tiempo = 0;
    this.camara = { yaw: -0.9, pitch: 0.12, dist: 3.9, vyaw: 0, vpitch: 0, distObj: 3.9, objetivo: null, reposo: 0, auto: true };
    this.centro = [0, -0.12, -0.04];
    this.calidad = 0;
    this.calidadAuto = true;
    this.fps = 60;
    this.objetivoMs = 1000 / 60; // lo fija el límite de fps elegido
    this._ema = 16.7;
    this._lentos = 0;
    this._rapidos = 0;
    this._fracasos = CALIDADES.map(() => 0);
    this.encuadreV = 1;
    this.encuadreObj = 1;
    this.subida = 0.03;
    this.subidaObj = 0.03;
    this.somas = [];
    this._cometa = 0;
    this._tmp = [0, 0, 0];
    this.nDendritas = 0;

    this.progSuperficie = this._programa(VS_SUPERFICIE, FS_NEON);
    this.progMalla = this._programa(VS_SUPERFICIE.replace("varying vec4 vColor; varying float vTam;", "varying vec4 vColor;").replace("gl_PointSize = tam; vTam = tam;", ""), FS_LINEA);
    this.progCinta = this._programa(VS_CINTA, FS_CINTA);
    this.progCabeza = this._programa(VS_CABEZA, FS_NEON);
    this.progDendrita = this._programa(VS_DENDRITA, FS_DENDRITA);
    this.progSoma = this._programa(VS_SOMA, FS_SOMA);

    gl.disable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE);
    gl.clearColor(0, 0, 0, 0);

    // Impulsos (dinámicos): estelas en cinta + cabezas, en anillo de ranuras.
    this.bufCometas = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, this.bufCometas);
    this._datosCometa = new Float32Array(SEG_COMETA * 4 * F_CINTA);
    const vacio = new Float32Array(MAX_COMETAS * SEG_COMETA * 4 * F_CINTA);
    for (let i = 0; i < MAX_COMETAS * SEG_COMETA * 4; i++) { vacio[i * F_CINTA + 10] = -1000; vacio[i * F_CINTA + 11] = 1; }
    gl.bufferData(gl.ARRAY_BUFFER, vacio, gl.DYNAMIC_DRAW);
    this.idxCometas = this._indicesCinta(MAX_COMETAS * SEG_COMETA);
    this.bufCabezasEvento = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, this.bufCabezasEvento);
    const vacioCab = new Float32Array(MAX_COMETAS * F_CABEZA);
    for (let i = 0; i < MAX_COMETAS; i++) { vacioCab[i * F_CABEZA + 12] = -1000; vacioCab[i * F_CABEZA + 13] = 1; }
    gl.bufferData(gl.ARRAY_BUFFER, vacioCab, gl.DYNAMIC_DRAW);
    this._datosCabeza = new Float32Array(F_CABEZA);

    this.redimensionar();
    // El lienzo puede nacer con tamaño 0 (pestaña oculta, ventana minimizada, panel plegado): se reajusta en cuanto
    // tenga tamaño, aunque no llegue ningún evento `resize` de la ventana.
    if (window.ResizeObserver) new ResizeObserver(() => this.redimensionar()).observe(canvas);

    // Si la tarjeta gráfica se reinicia (controlador, suspensión), se recarga la página: es lo más fiable.
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); setTimeout(() => location.reload(), 1500); });
  }

  // ---- utilidades GL

  _programa(vs, fs) {
    const gl = this.gl;
    const compilar = (tipo, fuente) => {
      const s = gl.createShader(tipo);
      gl.shaderSource(s, fuente);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error("Sombreador: " + gl.getShaderInfoLog(s));
      return s;
    };
    const p = gl.createProgram();
    gl.attachShader(p, compilar(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, compilar(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("Programa: " + gl.getProgramInfoLog(p));
    const info = { p, u: {}, a: {} };
    const nu = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < nu; i++) {
      const nombre = gl.getActiveUniform(p, i).name.replace("[0]", "");
      info.u[nombre] = gl.getUniformLocation(p, nombre);
    }
    const na = gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES);
    for (let i = 0; i < na; i++) {
      const nombre = gl.getActiveAttrib(p, i).name;
      info.a[nombre] = gl.getAttribLocation(p, nombre);
    }
    return info;
  }

  _bufer(datos, uso, tipo) {
    const gl = this.gl, b = gl.createBuffer();
    const destino = tipo || gl.ARRAY_BUFFER;
    gl.bindBuffer(destino, b);
    gl.bufferData(destino, datos, uso || gl.STATIC_DRAW);
    return b;
  }

  _atributos(prog, bufer, zancada, mapa) {
    const gl = this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER, bufer);
    for (const [nombre, tam, desp] of mapa) {
      const loc = prog.a[nombre];
      if (loc === undefined || loc < 0) continue;
      gl.enableVertexAttribArray(loc);
      gl.vertexAttribPointer(loc, tam, gl.FLOAT, false, zancada * 4, desp * 4);
    }
  }

  _apagar(prog) {
    const gl = this.gl;
    for (const k in prog.a) if (prog.a[k] >= 0) gl.disableVertexAttribArray(prog.a[k]);
  }

  // Índices de `segmentos` cintas (cuatro vértices y dos triángulos cada una).
  _indicesCinta(segmentos) {
    const gl = this.gl;
    const grande = segmentos * 4 > 65535;
    const idx = grande ? new Uint32Array(segmentos * 6) : new Uint16Array(segmentos * 6);
    for (let s = 0; s < segmentos; s++) {
      const v = s * 4, o = s * 6;
      idx[o] = v; idx[o + 1] = v + 1; idx[o + 2] = v + 2; idx[o + 3] = v + 2; idx[o + 4] = v + 1; idx[o + 5] = v + 3;
    }
    return { buf: this._bufer(idx, gl.STATIC_DRAW, gl.ELEMENT_ARRAY_BUFFER), tipo: grande ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, n: idx.length };
  }

  // Escribe en `d` (a partir de `o`) los cuatro vértices de cada segmento de una curva como cinta.
  _cinta(d, o, curva, segmentos, par, col) {
    const [p0, p1, p2, p3] = curva;
    // Vectores reutilizados: un impulso no deja basura para el recolector (se crean varios por segundo).
    let a = bezier(p0, p1, p2, p3, 0, this._ca || (this._ca = [0, 0, 0]));
    let b = this._cb || (this._cb = [0, 0, 0]);
    for (let s = 0; s < segmentos; s++) {
      const ta = s / segmentos, tb = (s + 1) / segmentos;
      bezier(p0, p1, p2, p3, tb, b);
      for (let k = 0; k < 4; k++) {
        d[o] = a[0]; d[o + 1] = a[1]; d[o + 2] = a[2];
        d[o + 3] = b[0]; d[o + 4] = b[1]; d[o + 5] = b[2];
        d[o + 6] = k < 2 ? 0 : 1; d[o + 7] = k % 2 ? 1 : -1;
        d[o + 8] = ta; d[o + 9] = tb;
        d[o + 10] = par[0]; d[o + 11] = par[1]; d[o + 12] = par[2];
        d[o + 13] = col[0]; d[o + 14] = col[1]; d[o + 15] = col[2];
        o += F_CINTA;
      }
      const t = a; a = b; b = t;
    }
    return o;
  }

  // ---- carga de geometría

  cargarCerebro(c) {
    const gl = this.gl;
    const n = c.nTotal || c.n;
    const v = new Float32Array(n * 13);
    for (let i = 0; i < n; i++) {
      v.set(c.pos.subarray(i * 3, i * 3 + 3), i * 13);
      v.set(c.nrm.subarray(i * 3, i * 3 + 3), i * 13 + 3);
      v.set((c.nrmLuz || c.nrm).subarray(i * 3, i * 3 + 3), i * 13 + 6);
      v.set(c.dat.subarray(i * 4, i * 4 + 4), i * 13 + 9);
    }
    this.bufSuperficie = this._bufer(v);
    this.nSuperficie = c.n;
    this.nGris = n - c.n;
    this.bufIndices = gl.createBuffer();
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.bufIndices);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(c.segmentos), gl.STATIC_DRAW);
    this.nIndices = c.segmentos.length;

    // Interior (núcleos, sustancia blanca) + polvo lejano (región 8: no reacciona a la actividad).
    const nPolvo = 360, ni = c.interior.n;
    const w = new Float32Array((ni + nPolvo) * 10);
    for (let i = 0; i < ni; i++) {
      w.set(c.interior.pos.subarray(i * 3, i * 3 + 3), i * 10);
      w.set(c.interior.dat.subarray(i * 4, i * 4 + 4), i * 10 + 6);
    }
    for (let i = 0; i < nPolvo; i++) {
      const r = 2.2 + c.azar() * 5.5, a = c.azar() * 6.283, h = (c.azar() * 2 - 1);
      const s = Math.sqrt(1 - h * h), o = (ni + i) * 10;
      w[o] = r * s * Math.cos(a); w[o + 1] = r * h * 0.8; w[o + 2] = r * s * Math.sin(a);
      w[o + 6] = 0.22 + c.azar() * 0.5; w[o + 7] = 8; w[o + 8] = 1.0 + c.azar() * 1.4; w[o + 9] = c.azar();
    }
    this.bufInterior = this._bufer(w);
    this.nInterior = ni;
    this.nPolvo = nPolvo;

    this.cerebro = c;
  }

  // Conexiones reales del código (grafo de llamadas). `lista`: [{curva, region, nac, muerte, col}]; `nac` > 0 hace
  // que la conexión crezca desde su origen en ese instante, y `muerte` > 0 que se retire.
  cargarConexiones(lista) {
    const gl = this.gl;
    let conexiones = lista;
    if (!this.indices32 && conexiones.length * SEG_FIBRA * 4 > 65535) conexiones = conexiones.slice(0, Math.floor(65535 / (SEG_FIBRA * 4)));
    const d = new Float32Array(conexiones.length * SEG_FIBRA * 4 * F_CINTA);
    let o = 0;
    for (const c of conexiones) o = this._cinta(d, o, c.curva, SEG_FIBRA, [c.nac || 0, c.muerte || 0, c.region], c.col);
    if (this.bufConexiones) { gl.deleteBuffer(this.bufConexiones); gl.deleteBuffer(this.idxConexiones.buf); }
    this.bufConexiones = this._bufer(d);
    this.idxConexiones = this._indicesCinta(conexiones.length * SEG_FIBRA);
    this.nConexiones = conexiones.length;
  }

  // Más líneas reales: `hilos` [{pts, region}] (cada módulo, por sus funciones en el orden del archivo) y
  // `memorias` [{curva, region}] (cada recuerdo, unido a la función de la que habla).
  cargarLineas({ hilos = [], memorias = [] } = {}) {
    const gl = this.gl;
    // Cada tramo de un hilo es una Bézier de Catmull-Rom: el hilo pasa por sus funciones sin esquinas.
    const tramos = [];
    for (const h of hilos) {
      const P = h.pts;
      for (let k = 0; k + 1 < P.length; k++) {
        const a = P[Math.max(0, k - 1)], b = P[k], c = P[k + 1], d = P[Math.min(P.length - 1, k + 2)];
        tramos.push({ curva: [b, b.map((x, e) => x + (c[e] - a[e]) / 6), c.map((x, e) => x - (d[e] - b[e]) / 6), c], region: h.region });
      }
    }
    const subir = (lista, seg, col) => {
      if (!this.indices32 && lista.length * seg * 4 > 65535) lista = lista.slice(0, Math.floor(65535 / (seg * 4)));
      const d = new Float32Array(lista.length * seg * 4 * F_CINTA);
      let o = 0;
      for (const c of lista) o = this._cinta(d, o, c.curva, seg, [0, 0, c.region], col);
      return { buf: this._bufer(d), idx: this._indicesCinta(lista.length * seg), n: lista.length };
    };
    for (const g of [this.hilos, this.memorias]) if (g) { gl.deleteBuffer(g.buf); gl.deleteBuffer(g.idx.buf); }
    this.hilos = tramos.length ? subir(tramos, 8, [0.16, 0.42, 0.98]) : null;
    this.memorias = memorias.length ? subir(memorias, SEG_FIBRA, [0.46, 0.38, 1.0]) : null;
  }

  // Resalta unas conexiones reales (al seleccionar una neurona, o las de una función que cambia o se adopta). No es
  // un impulso: no viaja nada, porque no hubo llamada; solo se ven más claras. `dur`: segundos (Infinity: hasta
  // que se pida otra cosa).
  resaltar(curvas, dur = 3) {
    const gl = this.gl;
    if (this._resalte) { gl.deleteBuffer(this._resalte.buf); gl.deleteBuffer(this._resalte.idx.buf); this._resalte = null; }
    if (!curvas || !curvas.length) return;
    const lista = curvas.slice(0, 64);
    const d = new Float32Array(lista.length * SEG_FIBRA * 4 * F_CINTA);
    let o = 0;
    for (const c of lista) o = this._cinta(d, o, c, SEG_FIBRA, [0, 0, 8], [0.62, 0.94, 1.0]);
    this._resalte = { buf: this._bufer(d), idx: this._indicesCinta(lista.length * SEG_FIBRA), t0: this.tiempo, dur };
  }

  // Neuronas con nombre. `lista`: [{pos, region, tipo, tam, semilla, estado, nac, muerte, ritmo, periodo, matiz}].
  // `dendritas`: {datos (x, y, z, t, índice de neurona), rangos} de generarDendritas.
  cargarSomas(lista, dendritas) {
    const gl = this.gl;
    this.somas = lista;
    const v = new Float32Array(lista.length * F_SOMA);
    const ritmos = lista.map((s) => empaquetarRitmo(s.ritmo));
    lista.forEach((s, i) => {
      const o = i * F_SOMA;
      v.set(s.pos, o);
      v[o + 3] = s.tam; v[o + 4] = s.tipo; v[o + 5] = s.semilla; v[o + 6] = s.region;
      v.set(ritmos[i], o + 7);
      v[o + 10] = s.periodo || 6; v[o + 11] = s.semilla; v[o + 12] = s.matiz ?? 0.5; v[o + 13] = s.region;
    });
    if (this.bufSomas) { gl.deleteBuffer(this.bufSomas); gl.deleteBuffer(this.bufSomasDin); gl.deleteBuffer(this.bufSomasVida); }
    this.bufSomas = this._bufer(v);
    this.somasDin = new Float32Array(lista.length * 2);
    lista.forEach((s, i) => { this.somasDin[i * 2] = s.fuego ?? -1000; this.somasDin[i * 2 + 1] = s.estado || 0; });
    this.bufSomasDin = this._bufer(this.somasDin, gl.DYNAMIC_DRAW);
    const vida = new Float32Array(lista.length * 2);
    lista.forEach((s, i) => { vida[i * 2] = s.nac || 0; vida[i * 2 + 1] = s.muerte || 0; });
    this.bufSomasVida = this._bufer(vida);
    this._somasSucias = false;

    // Dendritas: cada vértice lleva una copia de los rasgos de su neurona (ritmo, forma, vida).
    if (this.bufDendritas) { gl.deleteBuffer(this.bufDendritas); gl.deleteBuffer(this.bufDendritasFuego); }
    this.nDendritas = 0;
    this.rangosDendritas = null;
    if (dendritas && dendritas.datos.length) {
      const n = dendritas.datos.length / 5;
      const dv = new Float32Array(n * F_DENDRITA);
      for (let k = 0; k < n; k++) {
        const src = k * 5, o = k * F_DENDRITA, i = dendritas.datos[src + 4] | 0, s = lista[i];
        dv[o] = dendritas.datos[src]; dv[o + 1] = dendritas.datos[src + 1]; dv[o + 2] = dendritas.datos[src + 2];
        dv[o + 3] = dendritas.datos[src + 3];
        dv.set(ritmos[i], o + 4);
        dv[o + 7] = s.periodo || 6; dv[o + 8] = s.semilla; dv[o + 9] = s.matiz ?? 0.5; dv[o + 10] = s.region;
        dv[o + 11] = s.nac || 0; dv[o + 12] = s.muerte || 0;
      }
      this.bufDendritas = this._bufer(dv);
      this.dendritasFuego = new Float32Array(n).fill(-1000);
      this.bufDendritasFuego = this._bufer(this.dendritasFuego, gl.DYNAMIC_DRAW);
      this.rangosDendritas = dendritas.rangos;
      this.nDendritas = n;
    }
    this._dendritasSucias = false;
  }

  estadoSoma(i, estado) {
    if (i < 0 || i >= this.somas.length) return;
    this.somasDin[i * 2 + 1] = estado;
    this._somasSucias = true;
  }

  dispararSoma(i, retraso = 0) {
    if (i < 0 || i >= this.somas.length) return;
    const t = this.tiempo + retraso;
    this.somasDin[i * 2] = t;
    this._somasSucias = true;
    const r = this.rangosDendritas && this.rangosDendritas[i];
    if (r && r[1]) { this.dendritasFuego.fill(t, r[0], r[0] + r[1]); this._dendritasSucias = true; }
  }

  // ---- impulsos

  // Un impulso que recorre `curva` (cuatro puntos de control) una vez. Devuelve cuándo llega (segundos desde ahora).
  impulso(curva, { color = [0.35, 0.85, 1.0], dur = 0.6, retraso = 0, tam = 7 } = {}) {
    const gl = this.gl;
    const ranura = this._cometa;
    this._cometa = (this._cometa + 1) % MAX_COMETAS;
    const inicio = this.tiempo + retraso, inv = 1 / dur;
    this._cinta(this._datosCometa, 0, curva, SEG_COMETA, [inicio, inv, 8], color);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.bufCometas);
    gl.bufferSubData(gl.ARRAY_BUFFER, ranura * SEG_COMETA * 4 * F_CINTA * 4, this._datosCometa);
    const h = this._datosCabeza;
    h.set(curva[0], 0); h.set(curva[1], 3); h.set(curva[2], 6); h.set(curva[3], 9);
    h[12] = inicio; h[13] = inv; h[14] = 8; h[15] = tam;
    h.set(color, 16);
    gl.bindBuffer(gl.ARRAY_BUFFER, this.bufCabezasEvento);
    gl.bufferSubData(gl.ARRAY_BUFFER, ranura * F_CABEZA * 4, h);
    return retraso + dur;
  }

  // Onda que recorre la corteza desde un punto.
  onda(origen, retraso = 0) {
    const i = this._onda;
    this._onda = (i + 1) % 3;
    this.ondas[i * 4] = origen[0]; this.ondas[i * 4 + 1] = origen[1]; this.ondas[i * 4 + 2] = origen[2];
    this.ondas[i * 4 + 3] = this.tiempo + retraso;
  }

  // ---- cámara

  redimensionar() {
    const q = CALIDADES[this.calidad];
    const dpr = Math.min(window.devicePixelRatio || 1, 1.25);
    const w = Math.max(2, Math.round(this.canvas.clientWidth * dpr * q.res));
    const h = Math.max(2, Math.round(this.canvas.clientHeight * dpr * q.res));
    if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
    this.gl.viewport(0, 0, w, h);
    this.ancho = this.canvas.clientWidth; this.alto = this.canvas.clientHeight;
  }

  fijarCalidad(nivel, auto) {
    this.calidad = Math.max(0, Math.min(CALIDADES.length - 1, nivel));
    if (auto !== undefined) this.calidadAuto = auto;
    this._lentos = 0; this._rapidos = 0;
    this.redimensionar();
  }

  mirarHacia(p, dist) {
    const yaw = Math.atan2(-p[0], p[2]);
    const z = Math.hypot(p[0], p[2]);
    this.camara.objetivo = { yaw, pitch: Math.max(-1.2, Math.min(1.2, Math.atan2(p[1] - this.centro[1], z) * 0.8)) };
    if (dist) this.camara.distObj = dist;
    this.camara.reposo = 0;
  }

  _camara(dt) {
    const c = this.camara;
    c.reposo += dt;
    if (c.objetivo) {
      let dy = c.objetivo.yaw - c.yaw;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      const k = 1 - Math.exp(-dt * 3.2);
      c.yaw += dy * k;
      c.pitch += (c.objetivo.pitch - c.pitch) * k;
      if (Math.abs(dy) < 0.004 && Math.abs(c.objetivo.pitch - c.pitch) < 0.004) c.objetivo = null;
    } else {
      c.yaw += c.vyaw * dt;
      c.pitch += c.vpitch * dt;
      const roce = Math.exp(-dt * 3.0);
      c.vyaw *= roce; c.vpitch *= roce;
      if (c.auto && c.reposo > 5) c.yaw += dt * 0.085 * Math.min(1, (c.reposo - 5) / 3);
    }
    c.pitch = Math.max(-1.35, Math.min(1.35, c.pitch));
    c.dist += (c.distObj - c.dist) * (1 - Math.exp(-dt * 5));

    const ca = Math.cos(c.yaw), sa = Math.sin(c.yaw), cp = Math.cos(c.pitch), sp = Math.sin(c.pitch);
    const R = [ca, 0, sa, sp * sa, cp, -sp * ca, -cp * sa, sp, cp * ca]; // filas
    const t = this.centro;
    const tx = -(R[0] * t[0] + R[1] * t[1] + R[2] * t[2]);
    const ty = -(R[3] * t[0] + R[4] * t[1] + R[5] * t[2]);
    // En ventanas estrechas la cámara se aleja lo justo para que el cerebro quepa a lo ancho.
    this.encuadreV += (this.encuadreObj - this.encuadreV) * (1 - Math.exp(-dt * 3.5));
    const encuadre = Math.max(1, 1.02 / (this.ancho / Math.max(1, this.alto)), this.encuadreV);
    const tz = -(R[6] * t[0] + R[7] * t[1] + R[8] * t[2]) - c.dist * encuadre;
    const f = 1 / Math.tan((38 * Math.PI / 180) / 2), aspecto = this.ancho / Math.max(1, this.alto);
    const cerca = 0.2, lejos = 40, A = (lejos + cerca) / (cerca - lejos), B = 2 * lejos * cerca / (cerca - lejos);
    const m = this.mvp, fx = f / aspecto;
    m[0] = fx * R[0]; m[4] = fx * R[1]; m[8] = fx * R[2]; m[12] = fx * tx;
    m[1] = f * R[3]; m[5] = f * R[4]; m[9] = f * R[5]; m[13] = f * ty;
    m[2] = A * R[6]; m[6] = A * R[7]; m[10] = A * R[8]; m[14] = A * tz + B;
    m[3] = -R[6]; m[7] = -R[7]; m[11] = -R[8]; m[15] = -tz;
    // Desplazamiento vertical en pantalla (para dejar sitio a la ficha inferior): y_clip += dy · w.
    this.subida += (this.subidaObj - this.subida) * (1 - Math.exp(-dt * 3.5));
    m[1] += this.subida * m[3]; m[5] += this.subida * m[7]; m[9] += this.subida * m[11]; m[13] += this.subida * m[15];
    const r = this.rot; // por columnas
    r[0] = R[0]; r[1] = R[3]; r[2] = R[6]; r[3] = R[1]; r[4] = R[4]; r[5] = R[7]; r[6] = R[2]; r[7] = R[5]; r[8] = R[8];
    this._R = R;
  }

  // Punto 3D → píxeles CSS. Devuelve false si queda detrás de la cámara.
  proyectar(p, salida) {
    const m = this.mvp;
    const w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    if (w <= 0.01) return false;
    salida[0] = ((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w * 0.5 + 0.5) * this.ancho;
    salida[1] = (1 - ((m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w * 0.5 + 0.5)) * this.alto;
    salida[2] = w;
    return true;
  }

  // Cuánto mira hacia la cámara una dirección (para atenuar rótulos de la cara oculta).
  deFrente(n) {
    const R = this._R;
    return R ? R[6] * n[0] + R[7] * n[1] + R[8] * n[2] : 1;
  }

  // Neurona con nombre más cercana al cursor (en píxeles), o -1. Las que se están apagando no cuentan.
  somaEn(x, y, radio = 14) {
    let mejor = -1, md = radio * radio;
    const s = this._tmp;
    for (let i = 0; i < this.somas.length; i++) {
      if (this.somas[i].muerte) continue;
      if (!this.proyectar(this.somas[i].pos, s)) continue;
      const dx = s[0] - x, dy = s[1] - y, d = dx * dx + dy * dy;
      if (d < md) { md = d; mejor = i; }
    }
    return mejor;
  }

  // ---- fotograma

  _comunes(prog, ganancia) {
    const gl = this.gl;
    gl.useProgram(prog.p);
    gl.uniformMatrix4fv(prog.u.uMVP, false, this.mvp);
    if (prog.u.uRot) gl.uniformMatrix3fv(prog.u.uRot, false, this.rot);
    if (prog.u.uTime) gl.uniform1f(prog.u.uTime, this.tiempo);
    if (prog.u.uEscala) gl.uniform1f(prog.u.uEscala, this.canvas.height * 0.0078);
    if (prog.u.uAct) gl.uniform1fv(prog.u.uAct, this.act);
    if (prog.u.uOnda) gl.uniform4fv(prog.u.uOnda, this.ondas);
    if (prog.u.uTinte) gl.uniform3fv(prog.u.uTinte, TINTES);
    if (prog.u.uAlarma) gl.uniform1f(prog.u.uAlarma, this.alarma);
    if (prog.u.uGanancia) gl.uniform1f(prog.u.uGanancia, ganancia);
    if (prog.u.uTamano) gl.uniform1f(prog.u.uTamano, 1.0);
    if (prog.u.uRes) gl.uniform2f(prog.u.uRes, this.canvas.width / 2, this.canvas.height / 2);
  }

  fotograma(ahoraMs) {
    const gl = this.gl;
    const t = ahoraMs / 1000;
    const dt = Math.min(0.1, Math.max(0.001, t - (this._previo || t)));
    this._previo = t;
    this.tiempo = t;

    // Calidad adaptable: si no se sostienen ~55 fps, baja un escalón; si luego va sobrada, prueba a subir (cada
    // nivel admite dos fracasos). Los fotogramas de más de 120 ms no cuentan: son la pestaña en segundo plano o
    // un tirón del sistema, no la tarjeta gráfica.
    const crudo = (t - (this._antes || t)) * 1000;
    this._antes = t;
    if (crudo > 0 && crudo < 120) {
      this._ema += (crudo - this._ema) * 0.05;
      this.fps = 1000 / this._ema;
      if (this.calidadAuto && document.visibilityState === "visible") {
        // Relativo al límite de fps elegido: a 30 fps, 33 ms por fotograma no es ir lento.
        const objetivo = Math.max(16.7, this.objetivoMs);
        if (this._ema > objetivo * 1.17) this._lentos++; else this._lentos = Math.max(0, this._lentos - 2);
        if (this._ema < objetivo * 1.04) this._rapidos++; else this._rapidos = 0;
        if (this._lentos > 110 && this.calidad < CALIDADES.length - 1) {
          this._fracasos[this.calidad]++;
          this.fijarCalidad(this.calidad + 1);
        } else if (this._rapidos > 540 && this.calidad > 0 && this._fracasos[this.calidad - 1] < 2) {
          this.fijarCalidad(this.calidad - 1);
        }
      }
    } else {
      this._lentos = 0; this._rapidos = 0;
    }

    this._camara(dt);
    if (!this.cerebro) return;
    const q = CALIDADES[this.calidad];
    const escalaPx = Math.min(window.devicePixelRatio || 1, 1.25) * q.res;
    gl.clear(gl.COLOR_BUFFER_BIT);

    // 1. Malla de filamentos (crestas de los giros), superficie y capas de la sustancia gris.
    const mapaSup = [["aPos", 3, 0], ["aNrm", 3, 3], ["aLuz", 3, 6], ["aDat", 4, 9]];
    this._comunes(this.progMalla, 0.26);
    gl.uniform1f(this.progMalla.u.uRim, 1);
    this._atributos(this.progMalla, this.bufSuperficie, 13, mapaSup);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.bufIndices);
    gl.drawElements(gl.LINES, Math.floor(this.nIndices * q.frac / 2) * 2, gl.UNSIGNED_SHORT, 0);

    this._comunes(this.progSuperficie, 0.95);
    gl.uniform1f(this.progSuperficie.u.uRim, 1);
    gl.uniform1f(this.progSuperficie.u.uTamano, 1.25);
    this._atributos(this.progSuperficie, this.bufSuperficie, 13, mapaSup);
    gl.drawArrays(gl.POINTS, 0, Math.floor(this.nSuperficie * q.frac));
    if (this.nGris) {
      gl.uniform1f(this.progSuperficie.u.uRim, 0.55);
      gl.uniform1f(this.progSuperficie.u.uGanancia, 0.75);
      gl.uniform1f(this.progSuperficie.u.uTamano, 1.0);
      gl.drawArrays(gl.POINTS, this.nSuperficie, Math.floor(this.nGris * q.frac));
    }

    // 2. Interior (núcleos profundos, sustancia blanca) y polvo lejano: sin normales, sin luz de contorno.
    gl.uniform1f(this.progSuperficie.u.uRim, 0);
    gl.uniform1f(this.progSuperficie.u.uGanancia, 0.55);
    gl.uniform1f(this.progSuperficie.u.uTamano, 1.0);
    this._atributos(this.progSuperficie, this.bufInterior, 10, [["aPos", 3, 0], ["aDat", 4, 6]]);
    for (const nombre of ["aNrm", "aLuz"]) {
      const loc = this.progSuperficie.a[nombre];
      if (loc === undefined || loc < 0) continue;
      gl.disableVertexAttribArray(loc);
      gl.vertexAttrib3f(loc, 0, 0, 1);
    }
    gl.drawArrays(gl.POINTS, 0, this.nInterior + this.nPolvo);
    this._apagar(this.progSuperficie);

    // 4. Dendritas.
    if (this.nDendritas) {
      if (this._dendritasSucias) {
        gl.bindBuffer(gl.ARRAY_BUFFER, this.bufDendritasFuego);
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.dendritasFuego);
        this._dendritasSucias = false;
      }
      this._comunes(this.progDendrita, 1.0);
      this._atributos(this.progDendrita, this.bufDendritas, F_DENDRITA,
        [["aPos", 3, 0], ["aT", 1, 3], ["aRitmo", 3, 4], ["aForma", 4, 7], ["aVida", 2, 11]]);
      this._atributos(this.progDendrita, this.bufDendritasFuego, 1, [["aFuego", 1, 0]]);
      gl.drawArrays(gl.LINES, 0, this.nDendritas);
      this._apagar(this.progDendrita);
    }

    // 5. Conexiones reales (cintas) e impulsos (estelas en cinta).
    const mapaCinta = [["aA", 3, 0], ["aB", 3, 3], ["aExtLado", 2, 6], ["aT", 2, 8], ["aPar", 3, 10], ["aCol", 3, 13]];
    // Hilos de los módulos y líneas de los recuerdos: más tenues que las llamadas.
    for (const [g, ganancia, ancho] of [[this.hilos, 0.30, 0.75], [this.memorias, 0.24, 0.6]]) {
      if (!g) continue;
      this._comunes(this.progCinta, ganancia);
      gl.uniform1f(this.progCinta.u.uModo, 1);
      gl.uniform1f(this.progCinta.u.uAncho, ancho * escalaPx);
      this._atributos(this.progCinta, g.buf, F_CINTA, mapaCinta);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, g.idx.buf);
      gl.drawElements(gl.TRIANGLES, g.idx.n, g.idx.tipo, 0);
    }
    const r = this._resalte;
    if (r) {
      const edad = this.tiempo - r.t0, vida = r.dur === Infinity ? 1 : 1 - Math.min(1, Math.max(0, (edad - r.dur * 0.6) / (r.dur * 0.4)));
      if (vida <= 0) { this.resaltar(null); } else {
        this._comunes(this.progCinta, 0.95 * vida * Math.min(1, edad * 4));
        gl.uniform1f(this.progCinta.u.uModo, 1);
        gl.uniform1f(this.progCinta.u.uAncho, 1.4 * escalaPx);
        this._atributos(this.progCinta, r.buf, F_CINTA, mapaCinta);
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, r.idx.buf);
        gl.drawElements(gl.TRIANGLES, r.idx.n, r.idx.tipo, 0);
      }
    }
    if (this.nConexiones) {
      this._comunes(this.progCinta, 0.46);
      gl.uniform1f(this.progCinta.u.uModo, 1);
      gl.uniform1f(this.progCinta.u.uAncho, 0.85 * escalaPx);
      this._atributos(this.progCinta, this.bufConexiones, F_CINTA, mapaCinta);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.idxConexiones.buf);
      gl.drawElements(gl.TRIANGLES, this.idxConexiones.n, this.idxConexiones.tipo, 0);
    } else {
      this._comunes(this.progCinta, 1.0);
    }
    gl.uniform1f(this.progCinta.u.uModo, 2);
    gl.uniform1f(this.progCinta.u.uGanancia, 1.25);
    gl.uniform1f(this.progCinta.u.uAncho, 2.6 * escalaPx);
    this._atributos(this.progCinta, this.bufCometas, F_CINTA, mapaCinta);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.idxCometas.buf);
    gl.drawElements(gl.TRIANGLES, this.idxCometas.n, this.idxCometas.tipo, 0);
    this._apagar(this.progCinta);

    // 6. Cabezas de los impulsos.
    this._comunes(this.progCabeza, 1.3);
    this._atributos(this.progCabeza, this.bufCabezasEvento, F_CABEZA,
      [["aP0", 3, 0], ["aP1", 3, 3], ["aP2", 3, 6], ["aP3", 3, 9], ["aPar", 4, 12], ["aCol", 3, 16]]);
    gl.drawArrays(gl.POINTS, 0, MAX_COMETAS);
    this._apagar(this.progCabeza);

    // 7. Neuronas con nombre.
    if (this.somas.length) {
      if (this._somasSucias) {
        gl.bindBuffer(gl.ARRAY_BUFFER, this.bufSomasDin);
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.somasDin);
        this._somasSucias = false;
      }
      this._comunes(this.progSoma, 0.95);
      this._atributos(this.progSoma, this.bufSomas, F_SOMA, [["aPos", 3, 0], ["aInfo", 4, 3], ["aRitmo", 3, 7], ["aForma", 4, 10]]);
      this._atributos(this.progSoma, this.bufSomasDin, 2, [["aDin", 2, 0]]);
      this._atributos(this.progSoma, this.bufSomasVida, 2, [["aVida", 2, 0]]);
      gl.drawArrays(gl.POINTS, 0, this.somas.length);
      this._apagar(this.progSoma);
    }
  }
}
