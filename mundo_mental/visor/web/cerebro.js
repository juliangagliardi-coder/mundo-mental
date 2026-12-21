// Geometría procedural del cerebro: una nube de puntos sobre una superficie implícita (hemisferios, cerebelo,
// tronco), con los giros orientados como en un cerebro real y los surcos mayores donde terminan los sistemas.
// Todo es determinista (misma semilla → mismo cerebro) y se genera una sola vez al cargar.
//
// Ejes: x = derecha, y = arriba, z = delante (frente).
//
// Lógica anatómica que se respeta:
// - Los lóbulos (y por tanto los sistemas) los separan los surcos mayores: el central (frontal | parietal), la
//   cisura de Silvio (temporal debajo) y el parieto-occipital (occipital detrás). Los surcos se dibujan justo ahí.
// - Los giros siguen su orientación real: frontales de delante atrás, precentral y postcentral paralelos al surco
//   central, temporales paralelos a Silvio; el occipital, más irregular.
// - Hemisferio derecho: el código de Mundo Mental (la propia mente). Izquierdo: el código que trabaja. Las llamadas
//   entre ambos cruzan por el cuerpo calloso; las que van de un sistema a otro, por haces de sustancia blanca.

export const REGIONES = [
  { id: 0, clave: "modelo", nombre: "MODELO", anatomia: "corteza prefrontal", papel: "El modelo de lenguaje: escribe los candidatos" },
  { id: 1, clave: "corazon", nombre: "CORAZÓN", anatomia: "lóbulo frontal", papel: "Decide: propone, compara y adopta" },
  { id: 2, clave: "evaluador", nombre: "EVALUADOR", anatomia: "lóbulo parietal", papel: "Prueba cada candidato contra el original" },
  { id: 3, clave: "escaner", nombre: "ESCÁNER", anatomia: "lóbulo occipital", papel: "Lee el código y elige el objetivo" },
  { id: 4, clave: "memoria", nombre: "MEMORIA", anatomia: "lóbulo temporal", papel: "Recuerda lo que funcionó y lo que no" },
  { id: 5, clave: "autoridad", nombre: "AUTORIDAD", anatomia: "cerebelo", papel: "Escribe en disco con respaldo y rollback" },
  { id: 6, clave: "daemon", nombre: "DAEMON", anatomia: "tronco encefálico", papel: "El ritmo: ciclos autónomos" },
  { id: 7, clave: "guardian", nombre: "GUARDIÁN", anatomia: "tálamo", papel: "Vigila: tests del proyecto y alarmas" },
];

// Módulos de Mundo Mental → región donde viven sus funciones. Lo demás es «código que trabaja» (hemisferio izquierdo).
const MODULO_A_REGION = {
  modelos: 0, razonador: 0, cerebro_local: 0,
  corazon: 1, prompt_reforma: 1, adopcion: 1, imports_conocidos: 1,
  evaluador: 2, curiosidad: 2, sondeo: 2, tierra: 2, banco_tareas: 2,
  escaner_ast: 3, triage_evolutivo: 3,
  biblioteca_v3: 4, genoma_vivo: 4, evidencia: 4,
  autoridad: 5, cirujano_ast: 5,
  daemon: 6, cli: 6, pulso: 6, tipos: 6, __init__: 6, __main__: 6,
  observacion: 7, sistema_nervioso: 7,
};

export function regionDeModulo(archivo, raiz) {
  if (raiz !== "proyecto") return -1;
  const ruta = archivo.replace(/\\/g, "/");
  if (!ruta.startsWith("mundo_mental/")) return -1;
  if (ruta.includes("/visor/")) return 3; // el visor: la corteza visual, junto al escáner
  const base = ruta.split("/").pop().replace(/\.py$/, "");
  return Object.prototype.hasOwnProperty.call(MODULO_A_REGION, base) ? MODULO_A_REGION[base] : -1;
}

// ---------------------------------------------------------------- azar y ruido

export function azar(semilla) {
  let a = semilla >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hashTexto(texto) {
  let h = 2166136261;
  for (let i = 0; i < texto.length; i++) {
    h ^= texto.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function crearRuido(semilla) {
  const rnd = azar(semilla);
  const perm = new Uint8Array(256);
  for (let i = 0; i < 256; i++) perm[i] = i;
  for (let i = 255; i > 0; i--) {
    const j = (rnd() * (i + 1)) | 0;
    const t = perm[i]; perm[i] = perm[j]; perm[j] = t;
  }
  const p = new Uint8Array(512);
  for (let i = 0; i < 512; i++) p[i] = perm[i & 255];
  const grad = (h, x, y, z) => {
    h &= 15;
    const u = h < 8 ? x : y;
    const v = h < 4 ? y : (h === 12 || h === 14 ? x : z);
    return ((h & 1) ? -u : u) + ((h & 2) ? -v : v);
  };
  const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
  return function (x, y, z) {
    const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z);
    x -= X; y -= Y; z -= Z;
    const xi = X & 255, yi = Y & 255, zi = Z & 255;
    const u = fade(x), v = fade(y), w = fade(z);
    const A = p[xi] + yi, AA = p[A] + zi, AB = p[A + 1] + zi;
    const B = p[xi + 1] + yi, BA = p[B] + zi, BB = p[B + 1] + zi;
    const l = (a, b, t) => a + (b - a) * t;
    return l(
      l(l(grad(p[AA], x, y, z), grad(p[BA], x - 1, y, z), u), l(grad(p[AB], x, y - 1, z), grad(p[BB], x - 1, y - 1, z), u), v),
      l(l(grad(p[AA + 1], x, y, z - 1), grad(p[BA + 1], x - 1, y, z - 1), u),
        l(grad(p[AB + 1], x, y - 1, z - 1), grad(p[BB + 1], x - 1, y - 1, z - 1), u), v),
      w);
  };
}

const ruido = crearRuido(20261117);

// ---------------------------------------------------------------- superficie implícita

const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const smax = (a, b, k) => -smin(-a, -b, k);
const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const mezclar = (a, b, t) => a + (b - a) * t;

function elipsoide(x, y, z, cx, cy, cz, rx, ry, rz) {
  const dx = (x - cx) / rx, dy = (y - cy) / ry, dz = (z - cz) / rz;
  const k0 = Math.sqrt(dx * dx + dy * dy + dz * dz);
  const ex = dx / rx, ey = dy / ry, ez = dz / rz;
  const k1 = Math.sqrt(ex * ex + ey * ey + ez * ez);
  return k1 > 1e-9 ? k0 * (k0 - 1) / k1 : -Math.min(rx, ry, rz);
}

// Elipsoide con el eje largo inclinado `ang` radianes (positivo: el extremo delantero baja).
function elipsoideInclinado(x, y, z, cx, cy, cz, rx, ry, rz, ang) {
  const dy = y - cy, dz = z - cz, c = Math.cos(ang), s = Math.sin(ang);
  return elipsoide(x, dy * c + dz * s, -dy * s + dz * c, cx, 0, 0, rx, ry, rz);
}

function capsula(x, y, z, ax, ay, az, bx, by, bz, ra, rb) {
  const px = x - ax, py = y - ay, pz = z - az;
  const vx = bx - ax, vy = by - ay, vz = bz - az;
  let t = (px * vx + py * vy + pz * vz) / (vx * vx + vy * vy + vz * vz);
  t = t < 0 ? 0 : t > 1 ? 1 : t;
  const qx = px - vx * t, qy = py - vy * t, qz = pz - vz * t;
  return Math.sqrt(qx * qx + qy * qy + qz * qz) - (ra + (rb - ra) * t);
}

// Un hemisferio (simétrico en |x|). Vista lateral: bóveda alta sobre el surco central, polo frontal redondeado y
// algo más bajo, polo occipital más estrecho; la cara inferior es plana delante (superficie orbitaria) y detrás
// (apoyada en el tentorio, sobre el cerebelo), y por debajo cuelga el lóbulo temporal con el polo hacia delante.
// Vista superior: un huevo más ancho atrás (parietal) que delante.
function sdCerebro(x, y, z) {
  const ax = Math.abs(x);
  let d = elipsoide(ax, y, z, 0.40, 0.12, -0.10, 0.45, 0.53, 0.84);                 // cuerpo
  d = smin(d, elipsoide(ax, y, z, 0.31, 0.06, 0.46, 0.31, 0.43, 0.48), 0.22);      // lóbulo frontal
  d = smin(d, elipsoide(ax, y, z, 0.45, 0.18, -0.34, 0.42, 0.46, 0.50), 0.20);     // ensanchamiento parietal
  d = smin(d, elipsoide(ax, y, z, 0.30, 0.02, -0.72, 0.29, 0.37, 0.34), 0.16);     // polo occipital
  d = smax(d, -(y + 0.25), 0.10);                                                   // suelo orbitario y tentorial
  d = smin(d, elipsoideInclinado(ax, y, z, 0.55, -0.27, 0.12, 0.25, 0.23, 0.50, 0.26), 0.07); // temporal
  d = smax(d, -capsula(ax, y, z, 0.82, -0.10, 0.54, 0.76, 0.04, -0.22, 0.05, 0.035), 0.05);   // cisura de Silvio
  d = smax(d, 0.028 - ax, 0.045);                                                    // cisura interhemisférica
  return d;
}

function sdCerebelo(x, y, z) {
  const ax = Math.abs(x);
  let d = elipsoide(ax, y, z, 0.27, -0.50, -0.62, 0.33, 0.21, 0.27);
  d = smin(d, elipsoide(ax, y, z, 0.0, -0.52, -0.66, 0.16, 0.18, 0.24), 0.08); // vermis
  return d;
}

function sdTronco(x, y, z) {
  let d = capsula(x, y, z, 0, -0.34, -0.24, 0, -1.06, -0.47, 0.125, 0.07);
  d = smin(d, elipsoide(x, y, z, 0, -0.56, -0.19, 0.175, 0.13, 0.14), 0.06); // protuberancia
  return d;
}

const sdTalamo = (x, y, z) => elipsoide(Math.abs(x), y, z, 0.105, -0.10, -0.05, 0.10, 0.085, 0.15);

// Núcleos profundos. Estriado (putamen + caudado, con su cola en C): donde se elige una acción, ahí decide
// `adopcion`. Hipocampo (curvado a lo largo del temporal medial) y amígdala: la memoria.
const sdPutamen = (x, y, z) => elipsoide(Math.abs(x), y, z, 0.25, -0.06, 0.04, 0.07, 0.11, 0.17);
function sdCaudado(x, y, z) {
  const ax = Math.abs(x);
  let d = elipsoide(ax, y, z, 0.14, 0.05, 0.22, 0.06, 0.08, 0.10);
  d = smin(d, capsula(ax, y, z, 0.15, 0.09, 0.16, 0.17, 0.12, -0.12, 0.045, 0.03), 0.04);
  return smin(d, capsula(ax, y, z, 0.17, 0.12, -0.12, 0.27, -0.02, -0.32, 0.03, 0.016), 0.03);
}
function sdHipocampo(x, y, z) {
  const ax = Math.abs(x);
  const d = capsula(ax, y, z, 0.40, -0.25, 0.10, 0.38, -0.21, -0.16, 0.045, 0.042);
  return smin(d, capsula(ax, y, z, 0.38, -0.21, -0.16, 0.29, -0.09, -0.34, 0.042, 0.026), 0.03);
}
const sdAmigdala = (x, y, z) => elipsoide(Math.abs(x), y, z, 0.39, -0.26, 0.22, 0.05, 0.045, 0.055);
const NUCLEOS = {
  estriado: { sd: (x, y, z) => Math.min(sdPutamen(x, y, z), sdCaudado(x, y, z)), caja: [0.06, -0.20, -0.36, 0.34, 0.20, 0.34], region: 1 },
  hipocampo: { sd: sdHipocampo, caja: [0.22, -0.32, -0.40, 0.46, -0.04, 0.17], region: 4 },
  amigdala: { sd: sdAmigdala, caja: [0.32, -0.33, 0.15, 0.46, -0.20, 0.29], region: 4 },
  talamo: { sd: sdTalamo, caja: [0.0, -0.19, -0.21, 0.21, -0.01, 0.11], region: 7 },
  tronco: { sd: sdTronco, caja: [-0.18, -1.0, -0.5, 0.18, -0.36, -0.08], region: 6 },
};

// Un punto al azar dentro de un núcleo (lado: +1 derecho, −1 izquierdo, 0 los dos), o null.
function puntoEnNucleo(nucleo, rnd, lado = 1, margen = 0.008) {
  const { sd, caja } = nucleo;
  for (let k = 0; k < 400; k++) {
    let x = caja[0] + rnd() * (caja[3] - caja[0]);
    const y = caja[1] + rnd() * (caja[4] - caja[1]), z = caja[2] + rnd() * (caja[5] - caja[2]);
    if (lado < 0 || (lado === 0 && rnd() < 0.5)) x = -x;
    if (sd(x, y, z) < -margen && sdCerebro(x, y, z) < -0.01 || (nucleo === NUCLEOS.tronco && sd(x, y, z) < -margen)) return [x, y, z];
  }
  return null;
}

const PARTES = [
  { sd: sdCerebro, caja: [-0.95, -0.62, -1.12, 0.95, 0.74, 1.0] },
  { sd: sdCerebelo, caja: [-0.66, -0.76, -0.95, 0.66, -0.24, -0.30] },
  { sd: sdTronco, caja: [-0.22, -1.16, -0.56, 0.22, -0.28, -0.02] },
];
const PARTE_DE_REGION = [0, 0, 0, 0, 0, 1, 2, -1];

function gradiente(sd, x, y, z, salida) {
  const e = 0.004;
  const gx = sd(x + e, y, z) - sd(x - e, y, z);
  const gy = sd(x, y + e, z) - sd(x, y - e, z);
  const gz = sd(x, y, z + e) - sd(x, y, z - e);
  const l = Math.sqrt(gx * gx + gy * gy + gz * gz) || 1;
  salida[0] = gx / l; salida[1] = gy / l; salida[2] = gz / l;
}

// Lleva un punto a la superficie de una parte (0 cerebro, 1 cerebelo, 2 tronco). Devuelve [pos, normal].
export function aLaSuperficie(p, parte) {
  const sd = PARTES[parte].sd, g = [0, 0, 0];
  let [x, y, z] = p;
  for (let k = 0; k < 6; k++) {
    const d = sd(x, y, z);
    gradiente(sd, x, y, z, g);
    x -= g[0] * d; y -= g[1] * d; z -= g[2] * d;
    if (Math.abs(d) < 1e-4) break;
  }
  gradiente(sd, x, y, z, g);
  return [[x, y, z], [g[0], g[1], g[2]]];
}

// ---------------------------------------------------------------- surcos mayores y lóbulos

// Campos cuyo nivel cero es cada surco mayor (con un serpenteo suave, como en un cerebro de verdad). Las regiones
// se deciden con los mismos campos, así que el borde de cada sistema cae exactamente en su surco.
function campos(ax, y, z) {
  const n1 = ruido(ax * 2.3 + 11.0, y * 2.3, z * 2.3);
  const n2 = ruido(ax * 2.3, y * 2.3 + 5.0, z * 2.3 + 9.0);
  return {
    central: z - (0.08 - 0.34 * y) - 0.045 * n1,             // > 0: delante del surco central
    prefrontal: z - (0.50 - 0.30 * y) - 0.05 * n2,           // > 0: corteza prefrontal
    silvio: y - (-0.11 + (0.52 - z) * 0.184) - 0.03 * n2,    // < 0 (y lateral): lóbulo temporal
    occipital: z - (-0.64 + 0.10 * y) - 0.04 * n1,           // < 0: detrás del surco parieto-occipital
  };
}

function esTemporal(ax, y, z, c) {
  return (c.silvio < 0 && ax > 0.26 && z > -0.55 && z < 0.80) || (y < -0.27 && z > -0.52);
}

function regionDe(ax, y, z, c) {
  if (esTemporal(ax, y, z, c)) return 4;
  if (c.occipital < 0) return 3;
  if (c.prefrontal > 0) return 0;
  if (c.central > 0) return 1;
  return 2;
}

// Bandas de giros: 0 en el fondo de un surco, 1 en la cresta. El surco ocupa algo menos de un tercio del periodo,
// como en un cerebro real; más fino, quedaba por debajo de la separación entre puntos y no se veía.
const banda = (fase) => suave(0.28, 0.72, Math.abs(Math.sin(Math.PI * fase)));
const surco = (f, ancho) => suave(ancho * 0.45, ancho, Math.abs(f));

// Relieve de la corteza en un punto (coordenadas del hemisferio derecho).
function pliegue(ax, y, z, c, region) {
  const w = 0.30 * ruido(ax * 2.1 + 3.1, y * 2.1, z * 2.1) + 0.12 * ruido(ax * 6.5 + 17.0, y * 6.5, z * 6.5);
  let h;
  if (ax < 0.085) {
    // Cara medial (la que mira a la otra mitad): pliegues sin orientación.
    const n = ruido(ax * 4 + 2, y * 4.1, z * 4.1) + 0.3 * ruido(ax * 8.6 + 13, y * 8.6, z * 8.6);
    h = suave(0.0, 0.30, Math.abs(n));
  } else {
    const ang = Math.atan2(y - 0.02, ax - 0.06); // alrededor del eje largo del hemisferio
    if (region === 4) {
      h = banda(c.silvio / 0.115 + w);                                     // temporales: paralelos a Silvio
    } else if (region === 3) {
      h = banda((y * 0.8 + z * 0.5) / 0.13 + 1.7 * w);                     // occipital: irregular
    } else if (region === 0 || region === 1) {
      const largo = banda(ang / 0.50 + w);                                 // frontales: de delante atrás
      const motor = banda(c.central / 0.115 + 0.5 * w);                    // precentral: paralelo al central
      h = mezclar(motor, largo, suave(0.10, 0.22, c.central));
      // El polo frontal: los surcos frontales no llegan hasta él (si llegaran, convergerían como radios); allí los
      // giros son pequeños e irregulares, un laberinto.
      const n = ruido(ax * 4.3 + 5, y * 4.3, z * 4.3) + 0.3 * ruido(ax * 8.6 + 1, y * 8.6, z * 8.6);
      h = mezclar(h, suave(0.06, 0.34, Math.abs(n)), suave(0.50, 0.78, z + 0.15 * y));
    } else {
      const post = banda(-c.central / 0.115 + 0.5 * w);                    // postcentral
      const lobulillos = banda(ang / 0.62 + 1.3 * w);                      // parietal superior e inferior
      h = mezclar(post, lobulillos, suave(0.10, 0.22, -c.central));
    }
    // Surcos secundarios: ramas cortas que rompen la regularidad.
    const zona = suave(0.05, 0.25, ruido(ax * 3.0 + 31, y * 3.0, z * 3.0));
    h *= 1 - 0.75 * zona * (1 - suave(0.0, 0.07, Math.abs(ruido(ax * 7.0 + 9, y * 7.0, z * 7.0))));
  }
  // Surcos mayores: hondos, continuos, en el límite de cada sistema.
  h = Math.min(h, surco(c.central, 0.05));
  h = Math.min(h, surco(c.occipital, 0.045));
  if (ax > 0.24 && z > -0.62) h = Math.min(h, surco(c.silvio, 0.06));
  if (esTemporal(ax, y, z, c)) h = Math.min(h, 0.15 + 0.85 * surco(c.silvio + 0.13, 0.035)); // temporal superior
  return h;
}

// Región funcional de un punto de la corteza (ver REGIONES).
export function regionCortical(x, y, z) {
  const ax = Math.abs(x);
  return regionDe(ax, y, z, campos(ax, y, z));
}

// ---------------------------------------------------------------- generación

export function generarCerebro(opciones = {}) {
  const semilla = opciones.semilla || 20261116;
  const rnd = azar(semilla);
  const cuenta = Object.assign({ cerebro: 29000, cerebelo: 5000, tronco: 1500, interior: 700, talamo: 480, gris: 11000,
    estriado: 700, hipocampo: 650, amigdala: 160, blanca: 2600 }, opciones.cuenta);

  const total = cuenta.cerebro + cuenta.cerebelo + cuenta.tronco;
  const pos = new Float32Array(total * 3);
  const nrm = new Float32Array(total * 3);
  const luz = new Float32Array(total * 3); // normal de la superficie plegada: solo para iluminar
  const dat = new Float32Array(total * 4); // brillo, región, tamaño, semilla
  const g = [0, 0, 0];
  let n = 0;

  function muestrear(parte, cantidad) {
    const { sd, caja } = PARTES[parte];
    const fin = n + cantidad;
    let intentos = 0;
    while (n < fin && intentos < cantidad * 400) {
      intentos++;
      let x = caja[0] + rnd() * (caja[3] - caja[0]);
      let y = caja[1] + rnd() * (caja[4] - caja[1]);
      let z = caja[2] + rnd() * (caja[5] - caja[2]);
      let d = sd(x, y, z);
      if (d > 0.06 || d < -0.06) continue;
      for (let k = 0; k < 3; k++) { // proyección sobre la superficie
        gradiente(sd, x, y, z, g);
        x -= g[0] * d; y -= g[1] * d; z -= g[2] * d;
        d = sd(x, y, z);
      }
      gradiente(sd, x, y, z, g);
      // Puntos tapados por otra parte (corteza dentro del cerebelo, tronco dentro del cerebro): fuera.
      let tapado = false;
      for (let o = 0; o < PARTES.length; o++) if (o !== parte && PARTES[o].sd(x, y, z) < -0.012) { tapado = true; break; }
      if (tapado) continue;

      let brillo, region, tam;
      let lx = g[0], ly = g[1], lz = g[2];
      if (parte === 0) {
        const ax = Math.abs(x);
        const c = campos(ax, y, z);
        region = regionDe(ax, y, z, c);
        const h = pliegue(ax, y, z, c, region);
        if (h < 0.35 && rnd() < 0.80) continue; // los surcos casi vacíos: es lo que hace legibles los giros
        // Normal de la superficie ya plegada: la geométrica menos el gradiente tangencial del relieve.
        const e = 0.006, k = 0.05 * 2.2 / e; // relieve exagerado para la luz: se lee mejor
        const relieve = (px, py, pz) => { const a = Math.abs(px), cc = campos(a, py, pz); return pliegue(a, py, pz, cc, regionDe(a, py, pz, cc)); };
        let hx = (relieve(x + e, y, z) - h) * k, hy = (relieve(x, y + e, z) - h) * k, hz = (relieve(x, y, z + e) - h) * k;
        const hn = hx * g[0] + hy * g[1] + hz * g[2];
        hx -= hn * g[0]; hy -= hn * g[1]; hz -= hn * g[2];
        lx = g[0] - hx; ly = g[1] - hy; lz = g[2] - hz;
        const ll = Math.hypot(lx, ly, lz) || 1;
        lx /= ll; ly /= ll; lz /= ll;
        const hundir = (1 - h) * 0.05;
        x -= g[0] * hundir; y -= g[1] * hundir; z -= g[2] * hundir;
        brillo = 0.05 + 0.95 * h * h * h;
        tam = 0.75 + 1.1 * h;
      } else if (parte === 1) {
        // Folia del cerebelo: láminas casi horizontales, muy finas y apretadas.
        const s = Math.sin((y * 1.0 + z * 0.42) * 92 + 2.2 * ruido(x * 3, y * 3, z * 3));
        const h = 0.5 + 0.5 * s;
        if (h < 0.25 && rnd() < 0.5) continue;
        brillo = 0.12 + 0.75 * h * h;
        region = 5;
        tam = 0.95;
      } else {
        // Tronco: haces de fibras longitudinales.
        const ang = Math.atan2(x, z + 0.3);
        const h = 0.5 + 0.5 * Math.sin(ang * 14 + ruido(x * 5, y * 2, z * 5) * 2);
        brillo = 0.22 + 0.6 * h;
        region = 6;
        tam = 0.95;
      }
      pos[n * 3] = x; pos[n * 3 + 1] = y; pos[n * 3 + 2] = z;
      nrm[n * 3] = g[0]; nrm[n * 3 + 1] = g[1]; nrm[n * 3 + 2] = g[2];
      luz[n * 3] = lx; luz[n * 3 + 1] = ly; luz[n * 3 + 2] = lz;
      dat[n * 4] = brillo; dat[n * 4 + 1] = region; dat[n * 4 + 2] = tam; dat[n * 4 + 3] = rnd();
      n++;
    }
  }
  muestrear(0, cuenta.cerebro);
  const finCerebro = n;
  muestrear(1, cuenta.cerebelo);
  const finCerebelo = n;
  muestrear(2, cuenta.tronco);
  const nSuperficie = n;

  // Barajar: dibujar un prefijo del búfer es entonces una submuestra uniforme (calidad adaptable sin coste).
  const orden = new Uint32Array(nSuperficie);
  for (let i = 0; i < nSuperficie; i++) orden[i] = i;
  for (let i = nSuperficie - 1; i > 0; i--) { const j = (rnd() * (i + 1)) | 0; const t = orden[i]; orden[i] = orden[j]; orden[j] = t; }
  const P = new Float32Array(nSuperficie * 3), N = new Float32Array(nSuperficie * 3), D = new Float32Array(nSuperficie * 4);
  const L = new Float32Array(nSuperficie * 3);
  const parte = new Uint8Array(nSuperficie);
  for (let i = 0; i < nSuperficie; i++) {
    const o = orden[i];
    P.set(pos.subarray(o * 3, o * 3 + 3), i * 3);
    N.set(nrm.subarray(o * 3, o * 3 + 3), i * 3);
    L.set(luz.subarray(o * 3, o * 3 + 3), i * 3);
    D.set(dat.subarray(o * 4, o * 4 + 4), i * 4);
    parte[i] = o < finCerebro ? 0 : o < finCerebelo ? 1 : 2;
  }

  const porRegion = REGIONES.map(() => []);
  for (let i = 0; i < nSuperficie; i++) porRegion[D[i * 4 + 1] | 0].push(i);

  // ---- malla de filamentos: cada punto de una cresta se une a sus dos vecinos más próximos
  const celda = 0.045;
  const rejilla = new Map();
  const clave = (ix, iy, iz) => ((ix + 512) * 1024 + (iy + 512)) * 1024 + (iz + 512);
  for (let i = 0; i < nSuperficie; i++) {
    const k = clave(Math.floor(P[i * 3] / celda), Math.floor(P[i * 3 + 1] / celda), Math.floor(P[i * 3 + 2] / celda));
    let lista = rejilla.get(k);
    if (!lista) rejilla.set(k, (lista = []));
    lista.push(i);
  }
  const segmentos = [];
  const vistos = new Set();
  for (let i = 0; i < nSuperficie; i++) {
    const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2];
    const ix = Math.floor(x / celda), iy = Math.floor(y / celda), iz = Math.floor(z / celda);
    let a = -1, da = 1e9, b = -1, db = 1e9;
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
      const lista = rejilla.get(clave(ix + dx, iy + dy, iz + dz));
      if (!lista) continue;
      for (let q = 0; q < lista.length; q++) {
        const j = lista[q];
        if (j === i) continue;
        const ex = P[j * 3] - x, ey = P[j * 3 + 1] - y, ez = P[j * 3 + 2] - z;
        const d2 = ex * ex + ey * ey + ez * ez;
        if (d2 < da) { b = a; db = da; a = j; da = d2; } else if (d2 < db) { b = j; db = d2; }
      }
    }
    for (const j of [a, b]) {
      if (j < 0) continue;
      // En la corteza la malla solo une puntos de las crestas y del mismo lóbulo: surcos y límites quedan abiertos.
      if (parte[i] === 0 && (D[i * 4] < 0.32 || D[j * 4] < 0.32 || D[i * 4 + 1] !== D[j * 4 + 1])) continue;
      const k = i < j ? i * nSuperficie + j : j * nSuperficie + i;
      if (vistos.has(k)) continue;
      vistos.add(k);
      segmentos.push(i, j);
    }
  }
  const nSeg = segmentos.length / 2;
  for (let i = nSeg - 1; i > 0; i--) {
    const j = (rnd() * (i + 1)) | 0;
    const a0 = segmentos[i * 2], a1 = segmentos[i * 2 + 1];
    segmentos[i * 2] = segmentos[j * 2]; segmentos[i * 2 + 1] = segmentos[j * 2 + 1];
    segmentos[j * 2] = a0; segmentos[j * 2 + 1] = a1;
  }

  // ---- interior: neuronas dispersas dentro de los hemisferios y el tálamo
  const nInterior = cuenta.interior + cuenta.talamo;
  const IP = new Float32Array(nInterior * 3), ID = new Float32Array(nInterior * 4);
  const talamo = [];
  let m = 0, guardia = 0;
  while (m < cuenta.interior && guardia++ < cuenta.interior * 200) {
    const x = (rnd() * 2 - 1) * 0.9, y = -0.55 + rnd() * 1.25, z = -1.0 + rnd() * 2.0;
    if (sdCerebro(x, y, z) > -0.07) continue;
    IP[m * 3] = x; IP[m * 3 + 1] = y; IP[m * 3 + 2] = z;
    ID[m * 4] = 0.20 + 0.4 * rnd(); ID[m * 4 + 1] = regionCortical(x, y, z); ID[m * 4 + 2] = 0.8 + rnd() * 0.7; ID[m * 4 + 3] = rnd();
    m++;
  }
  guardia = 0;
  while (m < nInterior && guardia++ < cuenta.talamo * 400) {
    const x = (rnd() * 2 - 1) * 0.24, y = -0.22 + rnd() * 0.24, z = -0.24 + rnd() * 0.38;
    if (sdTalamo(x, y, z) > 0) continue;
    IP[m * 3] = x; IP[m * 3 + 1] = y; IP[m * 3 + 2] = z;
    ID[m * 4] = 0.55 + 0.45 * rnd(); ID[m * 4 + 1] = 7; ID[m * 4 + 2] = 1.0 + rnd() * 0.8; ID[m * 4 + 3] = rnd();
    talamo.push(m);
    m++;
  }

  // Centro de cada región en cada hemisferio (lado +1 derecho, −1 izquierdo).
  const centroDe = (r, lado) => {
    if (r === 7) return [lado * 0.10, -0.10, -0.05];
    let cx = 0, cy = 0, cz = 0, c = 0;
    for (const i of porRegion[r]) {
      if (r < 6 && P[i * 3] * lado < 0.05) continue;
      cx += P[i * 3]; cy += P[i * 3 + 1]; cz += P[i * 3 + 2]; c++;
    }
    return c ? [cx / c, cy / c, cz / c] : [0, 0, 0];
  };
  const centros = REGIONES.map((r) => centroDe(r.id, 1));
  // El rótulo se ancla en la superficie del hemisferio derecho: el punto de la región más cercano a su centro,
  // empujado hacia fuera.
  const anclas = centros.map((c, id) => {
    if (id === 7) return [0, -0.1, -0.05];
    let mejor = -1, md = 1e9;
    for (const i of porRegion[id]) {
      if (id < 6 && P[i * 3] < 0.05) continue;
      const dx = P[i * 3] - c[0] * 1.6, dy = P[i * 3 + 1] - c[1] * 1.3, dz = P[i * 3 + 2] - c[2] * 1.3;
      const d2 = dx * dx + dy * dy + dz * dz;
      if (d2 < md) { md = d2; mejor = i; }
    }
    return mejor < 0 ? c : [P[mejor * 3], P[mejor * 3 + 1], P[mejor * 3 + 2]];
  });

  // Núcleos de sustancia blanca: por donde pasan los haces entre sistemas (las llamadas de un sistema a otro se
  // agrupan aquí como los fascículos reales). Uno por región y hemisferio.
  const nucleos = [1, -1].map((lado) => REGIONES.map((r) => {
    if (r.id === 5) return [lado * 0.13, -0.40, -0.50];
    if (r.id === 6) return [0, -0.36, -0.25];
    if (r.id === 7) return [lado * 0.10, -0.10, -0.05];
    const c = centroDe(r.id, lado);
    return [lado * 0.22 + (c[0] - lado * 0.22) * 0.35, -0.02 + (c[1] + 0.02) * 0.45, c[2] * 0.70];
  }));
  const nucleo = (region, lado) => nucleos[lado < 0 ? 1 : 0][region];

  // ---- fibras de sustancia blanca: la estructura anatómica (estática, tenue)
  const fibras = [];
  const cortex = porRegion.slice(0, 5).flat();
  const elegir = (lista) => lista[(rnd() * lista.length) | 0];
  const punto = (i, hundido) => [P[i * 3] - N[i * 3] * hundido, P[i * 3 + 1] - N[i * 3 + 1] * hundido, P[i * 3 + 2] - N[i * 3 + 2] * hundido];
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const mezcla = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const ruidoso = (p, r) => [p[0] + (rnd() - 0.5) * r, p[1] + (rnd() - 0.5) * r, p[2] + (rnd() - 0.5) * r];
  const plan = Object.assign({ u: 900, asociacion: 700, callosas: 520, proyeccion: 560, tallo: 110, cerebelosas: 220 }, opciones.fibras);

  function buscar(criterio, intentos = 40) {
    for (let k = 0; k < intentos; k++) { const j = elegir(cortex); if (criterio(j)) return j; }
    return -1;
  }
  for (let k = 0; k < plan.u; k++) { // fibras en U: unen giros vecinos del mismo lóbulo
    const i = elegir(cortex), a = punto(i, 0.02);
    const j = buscar((q) => { const d = dist(a, punto(q, 0.02)); return d > 0.10 && d < 0.30 && P[q * 3] * P[i * 3] > 0 && D[q * 4 + 1] === D[i * 4 + 1]; });
    if (j < 0) continue;
    const b = punto(j, 0.02), d = dist(a, b);
    fibras.push({ p0: a, p1: punto(i, 0.02 + d * 0.55), p2: punto(j, 0.02 + d * 0.55), p3: b, region: D[i * 4 + 1], tipo: 0 });
  }
  for (let k = 0; k < plan.asociacion; k++) { // fascículos largos dentro de un hemisferio, por los núcleos
    const i = elegir(cortex), a = punto(i, 0.02), lado = Math.sign(P[i * 3]) || 1;
    const j = buscar((q) => P[q * 3] * lado > 0 && D[q * 4 + 1] !== D[i * 4 + 1]);
    if (j < 0) continue;
    const b = punto(j, 0.02);
    fibras.push({ p0: a, p1: ruidoso(mezcla(a, nucleo(D[i * 4 + 1], lado), 0.8), 0.06), p2: ruidoso(mezcla(b, nucleo(D[j * 4 + 1], lado), 0.8), 0.06), p3: b, region: D[i * 4 + 1], tipo: 1 });
  }
  for (let k = 0; k < plan.callosas; k++) { // cuerpo calloso: de un hemisferio al otro
    const i = elegir(cortex), a = punto(i, 0.02), lado = Math.sign(P[i * 3]) || 1;
    const j = buscar((q) => P[q * 3] * lado < 0 && Math.abs(P[q * 3 + 2] - a[2]) < 0.22 && Math.abs(P[q * 3 + 1] - a[1]) < 0.3, 60);
    if (j < 0) continue;
    const b = punto(j, 0.02), zc = Math.max(-0.55, Math.min(0.45, (a[2] + b[2]) * 0.45)), yc = 0.14 + (rnd() - 0.5) * 0.06;
    fibras.push({ p0: a, p1: [lado * 0.16, yc, zc], p2: [-lado * 0.16, yc, zc], p3: b, region: D[i * 4 + 1], tipo: 2 });
  }
  for (let k = 0; k < plan.proyeccion; k++) { // corona radiada: corteza ↔ tálamo
    const i = elegir(cortex), a = punto(i, 0.02), lado = Math.sign(P[i * 3]) || 1;
    const t = ruidoso([lado * 0.10, -0.10, -0.05], 0.10);
    fibras.push({ p0: a, p1: punto(i, 0.30), p2: mezcla(t, a, 0.34), p3: t, region: D[i * 4 + 1], tipo: 3 });
  }
  for (let k = 0; k < plan.tallo; k++) { // tálamo → tronco
    const lado = rnd() < 0.5 ? -1 : 1;
    const a = ruidoso([lado * 0.09, -0.12, -0.06], 0.08), y = -0.55 - rnd() * 0.5;
    const b = [(rnd() - 0.5) * 0.10, y, -0.24 + (y + 0.34) * 0.32 + (rnd() - 0.5) * 0.06];
    fibras.push({ p0: a, p1: [a[0] * 0.7, -0.3, -0.14], p2: [b[0], b[1] + 0.2, b[2] + 0.06], p3: b, region: 6, tipo: 4 });
  }
  for (let k = 0; k < plan.cerebelosas; k++) { // pedúnculos cerebelosos: cerebelo ↔ protuberancia
    const i = elegir(porRegion[5]), a = punto(i, 0.015);
    const b = ruidoso([0, -0.56, -0.24], 0.10);
    fibras.push({ p0: a, p1: punto(i, 0.14), p2: mezcla(b, a, 0.35), p3: b, region: 5, tipo: 5 });
  }

  // ---- volumen: la corteza tiene grosor. Bajo cada cresta, puntos más tenues a distintas profundidades (las capas
  // de la sustancia gris); en el cerebelo, una capa más fina. Sin esto el cerebro era una cáscara hueca.
  const nGris = cuenta.gris;
  const PT = new Float32Array((nSuperficie + nGris) * 3), NT = new Float32Array((nSuperficie + nGris) * 3);
  const LT = new Float32Array((nSuperficie + nGris) * 3), DT = new Float32Array((nSuperficie + nGris) * 4);
  PT.set(P); NT.set(N); LT.set(L); DT.set(D);
  for (let k = 0; k < nGris; k++) {
    let i = (rnd() * nSuperficie) | 0;
    for (let r = 0; r < 6 && parte[i] === 2; r++) i = (rnd() * nSuperficie) | 0;
    const cerebelo = parte[i] === 1;
    const hondo = (cerebelo ? 0.008 : 0.012) + (cerebelo ? 0.03 : 0.075) * Math.pow(rnd(), 1.5);
    const o = nSuperficie + k;
    for (let e = 0; e < 3; e++) {
      PT[o * 3 + e] = P[i * 3 + e] - N[i * 3 + e] * hondo + (rnd() - 0.5) * 0.008;
      NT[o * 3 + e] = N[i * 3 + e];
      LT[o * 3 + e] = L[i * 3 + e];
    }
    DT[o * 4] = Math.max(0.06, D[i * 4] * (0.62 - hondo * 5.5));
    DT[o * 4 + 1] = D[i * 4 + 1];
    DT[o * 4 + 2] = 0.55 + 0.35 * rnd();
    DT[o * 4 + 3] = rnd();
  }

  // ---- interior: además de lo anterior, los núcleos profundos y la sustancia blanca, puntos sueltos a lo largo de
  // los haces de fibras (se ve su recorrido al girar el cerebro).
  const extra = [];
  const anadir = (p, brillo, region, tam) => extra.push(p[0], p[1], p[2], brillo, region, tam, rnd());
  for (const [clave, cuantos] of [["estriado", cuenta.estriado], ["hipocampo", cuenta.hipocampo], ["amigdala", cuenta.amigdala]]) {
    const nucleo = NUCLEOS[clave];
    for (let k = 0; k < cuantos; k++) {
      const p = puntoEnNucleo(nucleo, rnd, 0, 0.0);
      if (p) anadir(p, 0.30 + 0.35 * rnd(), nucleo.region, 0.8 + 0.6 * rnd());
    }
  }
  const tmpB = [0, 0, 0];
  for (let k = 0; k < cuenta.blanca && fibras.length; k++) {
    const f = fibras[(rnd() * fibras.length) | 0];
    bezier(f.p0, f.p1, f.p2, f.p3, 0.12 + 0.76 * rnd(), tmpB);
    anadir([tmpB[0] + (rnd() - 0.5) * 0.014, tmpB[1] + (rnd() - 0.5) * 0.014, tmpB[2] + (rnd() - 0.5) * 0.014],
      0.14 + 0.14 * rnd(), f.region, 0.6 + 0.4 * rnd());
  }
  const nExtra = extra.length / 7;
  const IP2 = new Float32Array((nInterior + nExtra) * 3), ID2 = new Float32Array((nInterior + nExtra) * 4);
  IP2.set(IP); ID2.set(ID);
  for (let k = 0; k < nExtra; k++) {
    const o = nInterior + k;
    IP2.set(extra.slice(k * 7, k * 7 + 3), o * 3);
    ID2.set(extra.slice(k * 7 + 3, k * 7 + 7), o * 4);
  }

  return {
    n: nSuperficie, nTotal: nSuperficie + nGris, pos: PT, nrm: NT, nrmLuz: LT, dat: DT, parte,
    segmentos: new Uint32Array(segmentos),
    interior: { n: nInterior + nExtra, pos: IP2, dat: ID2, talamo },
    porRegion, centros, anclas, fibras, nucleo,
    azar: rnd,
  };
}

// Punto de una Bézier cúbica.
export function bezier(p0, p1, p2, p3, t, salida) {
  const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
  salida[0] = a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0];
  salida[1] = a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1];
  salida[2] = a * p0[2] + b * p1[2] + c * p2[2] + d * p3[2];
  return salida;
}

// ---------------------------------------------------------------- neuronas del código

// Módulos que viven en un núcleo profundo en vez de en la corteza: el genoma (lo que se consolida) en el hipocampo,
// la evidencia (que pesa lo vivido) en la amígdala y la decisión de adoptar en el estriado. La biblioteca, la memoria a
// largo plazo, vive en la corteza temporal, como en un cerebro real.
const NUCLEO_DE_MODULO = { genoma_vivo: "hipocampo", evidencia: "amigdala", adopcion: "estriado" };

const restar = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const normalizar = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };

// Muestreo de «mejor candidato»: de varios puntos posibles se queda con el más alejado de los ya puestos. Así las
// neuronas de un módulo se reparten por su volumen sin amontonarse y sin dibujar una figura regular. Es
// determinista y cada función solo depende de las anteriores del mismo archivo: añadir una al final no mueve nada.
function mejorCandidato(generar, puestos, intentos = 10) {
  let mejor = null, holgura = -1;
  for (let k = 0; k < intentos; k++) {
    const c = generar();
    if (!c) continue;
    let d = Infinity;
    for (const p of puestos) d = Math.min(d, (c.pos[0] - p[0]) ** 2 + (c.pos[1] - p[1]) ** 2 + (c.pos[2] - p[2]) ** 2);
    if (d > holgura) { holgura = d; mejor = c; }
  }
  return mejor;
}

// Coloca cada función como una neurona dentro del volumen del cerebro (no sobre su superficie):
// - un módulo de la corteza ocupa un área de su región, y sus funciones se reparten por el grosor de la sustancia
//   gris bajo esa área (más cerca de la superficie las primeras capas, alguna más honda);
// - los módulos de memoria van al hipocampo y a la amígdala, `adopcion` al estriado, el Guardián al tálamo y el
//   daemon a lo largo del tronco encefálico, cada módulo en su tramo;
// - Mundo Mental va al hemisferio derecho; el código que trabaja, al izquierdo (si no hay código de Mundo Mental a
//   la vista, el proyecto ocupa los dos).
export function colocarFunciones(cerebro, estructura) {
  const { pos: P, nrm: N, porRegion } = cerebro;
  const funciones = estructura.funciones;
  const porModulo = new Map();
  funciones.forEach((f, i) => {
    if (!porModulo.has(f.archivo)) porModulo.set(f.archivo, { archivo: f.archivo, raiz: f.raiz, indices: [] });
    porModulo.get(f.archivo).indices.push(i);
  });
  const modulos = [...porModulo.values()];
  for (const m of modulos) {
    m.indices.sort((a, b) => funciones[a].linea - funciones[b].linea);
    m.region = regionDeModulo(m.archivo, m.raiz);
    m.semilla = hashTexto(m.archivo);
    const base = m.archivo.split("/").pop().replace(/\.py$/, "");
    m.nucleo = m.region >= 0 ? (NUCLEO_DE_MODULO[base] || (m.region === 7 ? "talamo" : m.region === 6 ? "tronco" : null)) : null;
  }
  const hayMente = modulos.some((m) => m.region >= 0);
  const corteza = porRegion.slice(0, 5).flat();
  const somas = new Array(funciones.length);
  const parches = [];
  const tronco = modulos.filter((m) => m.nucleo === "tronco").sort((a, b) => a.semilla - b.semilla);

  modulos.sort((a, b) => a.semilla - b.semilla); // orden estable: un módulo nuevo apenas desplaza a los demás
  for (const m of modulos) {
    const rnd = azar(m.semilla);
    const puestos = [];
    const poner = (i, c) => { somas[i] = c; puestos.push(c.pos); };

    if (m.nucleo) {
      const nucleo = NUCLEOS[m.nucleo];
      const centro = m.nucleo === "talamo" ? [0.105, -0.10, -0.05] : m.nucleo === "hipocampo" ? [0.36, -0.20, -0.12]
        : m.nucleo === "amigdala" ? [0.39, -0.26, 0.22] : m.nucleo === "estriado" ? [0.22, -0.02, 0.04] : [0, -0.6, -0.3];
      // En el tronco cada módulo tiene su tramo, de arriba abajo.
      const tramo = tronco.indexOf(m), n = Math.max(1, tronco.length);
      m.indices.forEach((i) => {
        const c = mejorCandidato(() => {
          let p;
          if (m.nucleo === "tronco") {
            const t = (tramo + rnd()) / n, eje = [0, -0.36 - 0.58 * t, -0.25 - 0.19 * t];
            const a = rnd() * Math.PI * 2, r = 0.085 * Math.sqrt(rnd()) * (1 - 0.4 * t);
            p = [eje[0] + Math.cos(a) * r, eje[1], eje[2] + Math.sin(a) * r];
          } else p = puntoEnNucleo(nucleo, rnd, 1, 0.01);
          if (!p) return null;
          return { pos: p, nrm: normalizar(restar(p, m.nucleo === "tronco" ? [0, p[1], -0.25 - 0.19 * ((-0.36 - p[1]) / 0.58)] : centro)),
            region: nucleo.region, lado: 1, modulo: m.archivo, profundo: true };
        }, puestos, 12);
        if (c) poner(i, c);
      });
      continue;
    }

    const lado = m.region >= 0 ? 1 : (hayMente ? -1 : (m.semilla & 1 ? 1 : -1));
    const base = m.region >= 0 ? porRegion[m.region] : corteza;
    const candidatos = base.filter((j) => P[j * 3] * lado > 0.12 && (m.region >= 5 || N[j * 3 + 1] > -0.3));
    const lista = candidatos.length ? candidatos : base;
    const nf = m.indices.length;
    const radio = Math.min(0.28, 0.07 + 0.024 * Math.sqrt(nf));
    let centro = null, mejor = -Infinity;
    for (let k = 0; k < 48; k++) {
      const j = lista[(rnd() * lista.length) | 0];
      const c = [P[j * 3], P[j * 3 + 1], P[j * 3 + 2]];
      let holgura = Infinity;
      for (const o of parches) holgura = Math.min(holgura, Math.hypot(c[0] - o.c[0], c[1] - o.c[1], c[2] - o.c[2]) - (radio + o.r) * 0.8);
      if (holgura > mejor) { mejor = holgura; centro = c; }
      if (holgura > 0.02) break;
    }
    parches.push({ c: centro, r: radio });
    const parte = PARTE_DE_REGION[m.region >= 0 ? m.region : 0];
    const [c0, n0] = aLaSuperficie(centro, parte);
    const ref = Math.abs(n0[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    const t1 = normalizar([n0[1] * ref[2] - n0[2] * ref[1], n0[2] * ref[0] - n0[0] * ref[2], n0[0] * ref[1] - n0[1] * ref[0]]);
    const t2 = [n0[1] * t1[2] - n0[2] * t1[1], n0[2] * t1[0] - n0[0] * t1[2], n0[0] * t1[1] - n0[1] * t1[0]];
    const grosor = parte === 1 ? 0.05 : 0.11; // la sustancia gris del cerebelo es más fina
    m.indices.forEach((i) => {
      const c = mejorCandidato(() => {
        const a = rnd() * Math.PI * 2, r = radio * Math.sqrt(rnd());
        const p = [0, 1, 2].map((e) => c0[e] + (t1[e] * Math.cos(a) + t2[e] * Math.sin(a)) * r);
        const [s, nn] = aLaSuperficie(p, parte);
        const hondo = 0.012 + grosor * Math.pow(rnd(), 1.4);
        const q = [s[0] - nn[0] * hondo, s[1] - nn[1] * hondo, s[2] - nn[2] * hondo];
        return { pos: q, nrm: nn, region: m.region >= 0 ? m.region : regionCortical(q[0], q[1], q[2]),
          lado: Math.abs(q[0]) < 0.05 ? 0 : Math.sign(q[0]), modulo: m.archivo, profundo: false };
      }, puestos, 10);
      poner(i, c);
    });
  }
  return somas;
}

// Curva (Bézier cúbica) de una conexión entre dos neuronas, con lógica anatómica:
// - mismo módulo: fibra en U, un arco corto;
// - mismo sistema y hemisferio: fibra de asociación, por debajo;
// - de un hemisferio al otro: por el cuerpo calloso;
// - de un sistema a otro: por los núcleos de sustancia blanca de ambos (los haces se agrupan como fascículos).
export function curvaConexion(cerebro, a, b) {
  const pa = a.pos, pb = b.pos;
  const d = Math.hypot(pa[0] - pb[0], pa[1] - pb[1], pa[2] - pb[2]);
  const hacia = (p, n, h) => [p[0] + n[0] * h, p[1] + n[1] * h, p[2] + n[2] * h];
  const mezcla = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t];
  const radial = (s) => normalizar(s.pos);
  const na = a.nrm && (a.nrm[0] || a.nrm[1] || a.nrm[2]) ? a.nrm : radial(a);
  const nb = b.nrm && (b.nrm[0] || b.nrm[1] || b.nrm[2]) ? b.nrm : radial(b);
  if (a.modulo && a.modulo === b.modulo) {
    const h = 0.012 + d * 0.28;
    return [pa, hacia(mezcla(pa, pb, 0.2), na, h), hacia(mezcla(pa, pb, 0.8), nb, h), pb];
  }
  if (a.region === b.region && a.lado === b.lado) {
    const h = 0.04 + d * 0.28;
    return [pa, hacia(pa, na, -h), hacia(pb, nb, -h), pb];
  }
  const corteza = (s) => s.region <= 4 && !s.profundo;
  if (a.lado && b.lado && a.lado !== b.lado && corteza(a) && corteza(b)) {
    const zc = Math.max(-0.55, Math.min(0.45, (pa[2] + pb[2]) * 0.45));
    return [pa, [a.lado * 0.17, 0.15, zc], [b.lado * 0.17, 0.15, zc], pb];
  }
  return [pa, mezcla(pa, cerebro.nucleo(a.region, a.lado || 1), 0.8), mezcla(pb, cerebro.nucleo(b.region, b.lado || 1), 0.8), pb];
}

// Recuerdos: neuronas pequeñas dentro del hipocampo (y algunas en la amígdala), en los dos hemisferios.
export function colocarRecuerdos(cerebro, recuerdos) {
  return recuerdos.map((r) => {
    const rnd = azar(hashTexto(String(r.id)));
    const nucleo = rnd() < 0.18 ? NUCLEOS.amigdala : NUCLEOS.hipocampo;
    const p = puntoEnNucleo(nucleo, rnd, rnd() < 0.5 ? 1 : -1, 0.004) || [0.36, -0.2, -0.1];
    return { pos: p, nrm: normalizar(restar(p, [Math.sign(p[0]) * 0.36, -0.2, -0.1])), region: 4, lado: Math.sign(p[0]) || 1, modulo: "memoria", profundo: true };
  });
}

// Dendritas de cada neurona de función: su forma sale de su código, así que no hay dos iguales.
// - En la corteza, como una neurona piramidal: una dendrita apical hacia la superficie (más larga cuanto más largo el
//   código) que se abre en un penacho, y dendritas basales alrededor. En los núcleos, multipolar.
// - Cuántas basales: 2 + parámetros + complejidad/3 (entre 3 y 9). Se bifurcan si la función tiene ramas.
// Devuelve los vértices de segmentos (x, y, z, t a lo largo de la dendrita, índice de la neurona) y, por neurona,
// el tramo de vértices que le toca (para encender sus dendritas cuando dispara).
export function generarDendritas(somas, funciones) {
  const v = [];
  const rangos = [];
  const seg = (a, b, ta, tb, i) => v.push(a[0], a[1], a[2], ta, i, b[0], b[1], b[2], tb, i);
  const giro = (rnd, d, cuanto) => normalizar([d[0] + (rnd() - 0.5) * cuanto, d[1] + (rnd() - 0.5) * cuanto, d[2] + (rnd() - 0.5) * cuanto]);
  const avanzar = (p, d, l) => [p[0] + d[0] * l, p[1] + d[1] * l, p[2] + d[2] * l];
  const rama = (rnd, i, desde, dir, largo, tramos, t0, t1, bifurca) => {
    let p = desde, d = dir;
    for (let k = 0; k < tramos; k++) {
      d = giro(rnd, d, 0.55);
      const q = avanzar(p, d, largo / tramos);
      const ta = t0 + (t1 - t0) * (k / tramos), tb = t0 + (t1 - t0) * ((k + 1) / tramos);
      seg(p, q, ta, tb, i);
      if (bifurca && k === tramos - 2) rama(rnd, i, q, giro(rnd, d, 1.6), largo * 0.45, 1, tb, Math.min(1, tb + 0.3), false);
      p = q;
    }
    return p;
  };
  funciones.forEach((f, i) => {
    const s = somas[i];
    const inicio = v.length / 5;
    if (!s) { rangos.push([inicio, 0]); return; }
    const rnd = azar(hashTexto(f.id));
    const escala = 0.010 + 0.0055 * Math.log2(1 + (f.lineas || 4));
    const arriba = normalizar(s.nrm && (s.nrm[0] || s.nrm[1] || s.nrm[2]) ? s.nrm : s.pos);
    const ref = Math.abs(arriba[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    const t1 = normalizar([arriba[1] * ref[2] - arriba[2] * ref[1], arriba[2] * ref[0] - arriba[0] * ref[2], arriba[0] * ref[1] - arriba[1] * ref[0]]);
    const t2 = [arriba[1] * t1[2] - arriba[2] * t1[1], arriba[2] * t1[0] - arriba[0] * t1[2], arriba[0] * t1[1] - arriba[1] * t1[0]];
    const ramas = (f.cc || 1) > 3;
    const basales = Math.max(3, Math.min(9, 2 + (f.parametros || 0) + Math.floor((f.cc || 1) / 3)));
    if (!s.profundo) {
      const punta = rama(rnd, i, s.pos, arriba, escala * 3.4, 3, 0, 0.85, false);
      for (let k = 0; k < 2 + (ramas ? 1 : 0); k++) rama(rnd, i, punta, giro(rnd, arriba, 2.2), escala * 0.9, 1, 0.85, 1, false);
    }
    for (let k = 0; k < basales; k++) {
      const a = (k + rnd() * 0.6) / basales * Math.PI * 2;
      const plano = [0, 1, 2].map((e) => t1[e] * Math.cos(a) + t2[e] * Math.sin(a));
      const dir = s.profundo ? giro(rnd, plano, 1.4) : normalizar([plano[0] - arriba[0] * 0.35, plano[1] - arriba[1] * 0.35, plano[2] - arriba[2] * 0.35]);
      rama(rnd, i, s.pos, dir, escala * (1.3 + rnd() * 1.1), 2, 0, 1, ramas && rnd() < 0.6);
    }
    rangos.push([inicio, v.length / 5 - inicio]);
  });
  return { datos: new Float32Array(v), rangos };
}
