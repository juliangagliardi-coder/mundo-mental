// Sonido sintetizado (Web Audio, sin archivos): un fondo grave y tranquilo de sala de máquinas, tics de datos
// cuya cadencia sigue a la actividad real, y un timbre breve y distinto para cada tipo de suceso.

const ESCALA = [0, 2, 4, 7, 9, 12, 14, 16]; // pentatónica mayor: cualquier combinación suena bien

export class Sonido {
  constructor() {
    this.ctx = null;
    this.activo = false;
    this.volumen = 0.7;
    this.actividad = 0;
    this._proximoTic = 0;
    this._pensando = null;
  }

  iniciar() {
    if (this.ctx) { this.ctx.resume(); this.activo = true; this.maestro.gain.setTargetAtTime(this.volumen, this.ctx.currentTime, 0.3); return; }
    const C = window.AudioContext || window.webkitAudioContext;
    if (!C) return;
    const ctx = (this.ctx = new C());
    this.activo = true;

    this.maestro = ctx.createGain();
    this.maestro.gain.value = 0;
    this.maestro.gain.setTargetAtTime(this.volumen, ctx.currentTime, 1.2);
    const compresor = ctx.createDynamicsCompressor();
    compresor.threshold.value = -18; compresor.ratio.value = 4; compresor.attack.value = 0.01; compresor.release.value = 0.3;
    this.maestro.connect(compresor).connect(ctx.destination);

    // Reverberación corta de sala (respuesta al impulso sintética).
    const largo = Math.floor(ctx.sampleRate * 1.7);
    const impulso = ctx.createBuffer(2, largo, ctx.sampleRate);
    for (let c = 0; c < 2; c++) {
      const d = impulso.getChannelData(c);
      for (let i = 0; i < largo; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / largo, 2.6);
    }
    this.sala = ctx.createConvolver();
    this.sala.buffer = impulso;
    const retorno = ctx.createGain();
    retorno.gain.value = 0.32;
    this.sala.connect(retorno).connect(this.maestro);

    // Ruido blanco reutilizable.
    const nr = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const dn = nr.getChannelData(0);
    for (let i = 0; i < dn.length; i++) dn[i] = Math.random() * 2 - 1;
    this.ruido = nr;

    // Fondo: dos senos graves casi iguales (batido lento), un quinto suave y aire filtrado.
    this.fondo = ctx.createGain();
    this.fondo.gain.value = 0.5;
    this.fondo.connect(this.maestro);
    const filtroFondo = (this.filtroFondo = ctx.createBiquadFilter());
    filtroFondo.type = "lowpass"; filtroFondo.frequency.value = 220; filtroFondo.Q.value = 0.4;
    filtroFondo.connect(this.fondo);
    for (const [f, g, tipo] of [[55, 0.20, "sine"], [55.35, 0.18, "sine"], [82.5, 0.07, "sine"], [110.2, 0.035, "triangle"]]) {
      const o = ctx.createOscillator(), gn = ctx.createGain();
      o.type = tipo; o.frequency.value = f; gn.gain.value = g;
      o.connect(gn).connect(filtroFondo);
      o.start();
    }
    const aire = ctx.createBufferSource();
    aire.buffer = nr; aire.loop = true;
    const fa = ctx.createBiquadFilter();
    fa.type = "bandpass"; fa.frequency.value = 520; fa.Q.value = 0.6;
    const ga = (this.gananciaAire = ctx.createGain());
    ga.gain.value = 0.012;
    aire.connect(fa).connect(ga).connect(this.fondo);
    aire.start();
    const lfo = ctx.createOscillator(), gl = ctx.createGain();
    lfo.frequency.value = 0.07; gl.gain.value = 160;
    lfo.connect(gl).connect(fa.frequency);
    lfo.start();
  }

  silenciar(si) {
    if (!this.ctx) return;
    this.activo = !si;
    this.maestro.gain.setTargetAtTime(si ? 0 : this.volumen, this.ctx.currentTime, 0.15);
  }

  fijarVolumen(v) {
    this.volumen = v;
    if (this.ctx && this.activo) this.maestro.gain.setTargetAtTime(v, this.ctx.currentTime, 0.1);
  }

  // ---- piezas

  _env(ganancia, t, ataque, caida, pico) {
    ganancia.gain.setValueAtTime(0.0001, t);
    ganancia.gain.exponentialRampToValueAtTime(pico, t + ataque);
    ganancia.gain.exponentialRampToValueAtTime(0.0001, t + ataque + caida);
  }

  _nota(frec, { t = 0, dur = 0.25, pico = 0.06, tipo = "sine", sala = 0.5, ataque = 0.006, desliz = 0 } = {}) {
    const ctx = this.ctx, t0 = ctx.currentTime + t;
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = tipo;
    o.frequency.setValueAtTime(frec, t0);
    if (desliz) o.frequency.exponentialRampToValueAtTime(Math.max(20, frec * desliz), t0 + dur);
    this._env(g, t0, ataque, dur, pico);
    o.connect(g);
    g.connect(this.maestro);
    if (sala) { const s = ctx.createGain(); s.gain.value = sala; g.connect(s).connect(this.sala); }
    o.start(t0);
    o.stop(t0 + ataque + dur + 0.05);
  }

  _tic({ t = 0, frec = 3200, q = 6, pico = 0.03, dur = 0.012, sala = 0.15 } = {}) {
    const ctx = this.ctx, t0 = ctx.currentTime + t;
    const s = ctx.createBufferSource();
    s.buffer = this.ruido;
    const f = ctx.createBiquadFilter(), g = ctx.createGain();
    f.type = "bandpass"; f.frequency.value = frec; f.Q.value = q;
    this._env(g, t0, 0.001, dur, pico);
    s.connect(f).connect(g);
    g.connect(this.maestro);
    if (sala) { const r = ctx.createGain(); r.gain.value = sala; g.connect(r).connect(this.sala); }
    s.start(t0, Math.random() * 1.5, dur + 0.05);
  }

  _grado(n, base = 440) { return base * Math.pow(2, ESCALA[((n % ESCALA.length) + ESCALA.length) % ESCALA.length] / 12); }

  // ---- sucesos

  // Llamar en cada fotograma (o cada pocos): tics de datos cuya cadencia sigue la actividad.
  latido(actividad) {
    if (!this.ctx || !this.activo) return;
    this.actividad += (actividad - this.actividad) * 0.05;
    const ahora = this.ctx.currentTime;
    this.filtroFondo.frequency.setTargetAtTime(200 + 260 * this.actividad, ahora, 0.5);
    this.gananciaAire.gain.setTargetAtTime(0.010 + 0.022 * this.actividad, ahora, 0.5);
    if (ahora >= this._proximoTic) {
      const a = this.actividad;
      const rafaga = Math.random() < 0.18 + 0.3 * a ? 2 + ((Math.random() * 4) | 0) : 1;
      for (let i = 0; i < rafaga; i++) {
        this._tic({ t: i * (0.035 + Math.random() * 0.03), frec: 1800 + Math.random() * 3800, q: 5 + Math.random() * 6, pico: 0.006 + 0.016 * a + Math.random() * 0.006, dur: 0.008 + Math.random() * 0.012 });
      }
      this._proximoTic = ahora + (0.25 + Math.random() * 1.6) / (0.5 + 2.6 * a);
    }
  }

  pulso(n = 0) {
    if (!this.ctx || !this.activo) return;
    this._nota(this._grado(n, 660), { dur: 0.16, pico: 0.028, sala: 0.6, desliz: 0.985 });
  }

  paso(n = 0) { // un paso del ciclo: dos notas breves ascendentes
    if (!this.ctx || !this.activo) return;
    this._nota(this._grado(n, 392), { dur: 0.22, pico: 0.04, tipo: "triangle" });
    this._nota(this._grado(n + 2, 392), { t: 0.07, dur: 0.26, pico: 0.035 });
    this._tic({ frec: 2600, pico: 0.02 });
  }

  pensando(si) { // el modelo escribe: un flujo tenue y granulado mientras dura
    if (!this.ctx) return;
    const ctx = this.ctx;
    if (si && !this._pensando && this.activo) {
      const s = ctx.createBufferSource();
      s.buffer = this.ruido; s.loop = true;
      const f = ctx.createBiquadFilter(); f.type = "bandpass"; f.frequency.value = 2400; f.Q.value = 3.5;
      const trem = ctx.createGain(); trem.gain.value = 0.012; // con el LFO cuadrado: 0 ↔ 0.024 (granulado, sin invertir fase)
      const lfo = ctx.createOscillator(); lfo.type = "square"; lfo.frequency.value = 13;
      const prof = ctx.createGain(); prof.gain.value = 0.012;
      lfo.connect(prof).connect(trem.gain);
      const lfo2 = ctx.createOscillator(); lfo2.frequency.value = 0.31;
      const prof2 = ctx.createGain(); prof2.gain.value = 900;
      lfo2.connect(prof2).connect(f.frequency);
      const g = ctx.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(1, ctx.currentTime, 0.4);
      s.connect(f).connect(trem).connect(g).connect(this.maestro);
      const tono = ctx.createOscillator(); tono.type = "sine"; tono.frequency.value = 196;
      const gt = ctx.createGain(); gt.gain.value = 0.018;
      tono.connect(gt).connect(g);
      s.start(); lfo.start(); lfo2.start(); tono.start();
      this._pensando = { g, nodos: [s, lfo, lfo2, tono] };
    } else if (!si && this._pensando) {
      const p = this._pensando;
      this._pensando = null;
      p.g.gain.setTargetAtTime(0, ctx.currentTime, 0.25);
      setTimeout(() => p.nodos.forEach((n) => { try { n.stop(); } catch (e) { /* ya parado */ } }), 1500);
    }
  }

  equivalente() {
    if (!this.ctx || !this.activo) return;
    [0, 2, 4].forEach((n, i) => this._nota(this._grado(n, 523.25), { t: i * 0.09, dur: 0.4, pico: 0.045, sala: 0.7 }));
  }

  rechazo() {
    if (!this.ctx || !this.activo) return;
    this._nota(196, { dur: 0.35, pico: 0.06, tipo: "triangle", desliz: 0.84 });
    this._nota(185, { t: 0.12, dur: 0.45, pico: 0.045, desliz: 0.8 });
    this._tic({ frec: 700, q: 2, pico: 0.05, dur: 0.05 });
  }

  adoptado() {
    if (!this.ctx || !this.activo) return;
    this._nota(55, { dur: 1.4, pico: 0.22, desliz: 0.6, sala: 0.2 }); // golpe grave
    [261.63, 329.63, 392.0, 587.33, 783.99].forEach((f, i) => {
      this._nota(f, { t: 0.05 + i * 0.07, dur: 2.6, pico: 0.05, ataque: 0.25, sala: 0.9 });
      this._nota(f * 2.001, { t: 0.1 + i * 0.07, dur: 1.8, pico: 0.012, ataque: 0.3, sala: 0.9 });
    });
    for (let i = 0; i < 10; i++) this._tic({ t: 0.2 + i * 0.05 + Math.random() * 0.03, frec: 3000 + Math.random() * 5000, pico: 0.02 });
  }

  alarma() {
    if (!this.ctx || !this.activo) return;
    for (let i = 0; i < 2; i++) {
      this._nota(146.83, { t: i * 0.42, dur: 0.3, pico: 0.09, tipo: "sawtooth", sala: 0.4, desliz: 0.94 });
      this._nota(155.56, { t: i * 0.42, dur: 0.3, pico: 0.06, tipo: "triangle", sala: 0.4 });
    }
  }

  recuerdo() {
    if (!this.ctx || !this.activo) return;
    this._nota(880, { dur: 0.7, pico: 0.03, sala: 0.9, ataque: 0.02 });
    this._nota(1318.5, { t: 0.11, dur: 0.9, pico: 0.022, sala: 0.9, ataque: 0.02 });
  }

  escritura() {
    if (!this.ctx || !this.activo) return;
    for (let i = 0; i < 7; i++) this._tic({ t: i * 0.045, frec: 1500 + i * 260, q: 9, pico: 0.035, dur: 0.02 });
    this._nota(98, { dur: 0.35, pico: 0.07, tipo: "triangle" });
  }

  interfaz() {
    if (!this.ctx || !this.activo) return;
    this._tic({ frec: 4200, q: 8, pico: 0.025, dur: 0.01, sala: 0 });
  }
}
