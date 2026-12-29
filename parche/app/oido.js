/* El sonido de Estudio en directo: voz con o sin ruido, música que se aparta y efectos en su fotograma. Las cuentas son las de estudio/mezclar.py. */
const F = 30, db = x => 10 ** (x / 20), lim = (x, a, b) => Math.min(b, Math.max(a, x));

/* cuánto suena la música en cada fotograma, de 0 a 1 */
function sobre(N, habla, agacha, hush) {
  const v = new Float32Array(N); for (const [a, b] of habla) v.fill(1, a, Math.min(b, N));
  const q = new Float32Array(N); for (let i = 0; i < N; i++) { let m = 0; for (let k = i; k < Math.min(N, i + 4); k++) m = Math.max(m, v[k]); q[i] = Math.max(m, i ? q[i - 1] - 1 / 12 : 0) }
  const p = i => q[lim(i, 0, N - 1)], fin = Math.min(N, 18);
  return Float32Array.from(q, (_, i) => hush.some(([a, b]) => i >= a && i < b) ? 0 : db(-agacha * (p(i - 2) + 2 * p(i - 1) + 3 * p(i) + 2 * p(i + 1) + p(i + 2)) / 9) * (i >= N - fin ? ((N - i) / fin) ** 1.5 : 1));
}

export function oido(video, { niveles, clases, listo, tiempo = t => t }) {
  const buf = new Map(), hechos = new Map(); let ctx, g, mu, curva = new Float32Array(1), Q = null, corre = false, mudo = false, reloj = 0, toca = '';
  /* cada efecto se carga una vez: igualado de volumen y sabiendo dónde tiene el golpe */
  function sonido(n) {
    if (buf.has(n)) return buf.get(n); const s = { b: null, pico: 0, g: db(-12 - (niveles[n] ?? -12)) }; buf.set(n, s);
    fetch('/e/sonido/' + encodeURIComponent(n)).then(r => r.arrayBuffer()).then(d => new OfflineAudioContext(2, 1, 48000).decodeAudioData(d)).then(b => {
      const C = [0, b.numberOfChannels - 1].map(i => b.getChannelData(i)), m = 480, L = Math.min(b.length, 12 * 48000); let e = 0, max = -1; const env = [];
      for (let i = 0; i < L; i++) { e += (C[0][i] ** 2 + C[1][i] ** 2) / 2; if (i >= m) e -= (C[0][i - m] ** 2 + C[1][i - m] ** 2) / 2; if (e > max) { max = e; s.pico = Math.max(0, i - m / 2) / 48000 } if (i % m == m - 1) env.push(Math.sqrt(Math.max(0, e) / m)) }
      s.env = env; s.b = b; listo() }).catch(() => {}); return s;
  }
  function abre() {
    if (ctx) return ctx.resume(); ctx = new AudioContext(); g = {}; for (const k of ['limpia', 'cruda', 'musica', 'fx', 'sube', 'todo', 'fuera']) g[k] = ctx.createGain();
    const v = ctx.createMediaElementSource(video), dos = ctx.createChannelSplitter(2), tope = ctx.createDynamicsCompressor(); Object.assign(tope.threshold, { value: -2 }); tope.ratio.value = 20; tope.knee.value = 0; tope.attack.value = .002; tope.release.value = .06;
    v.connect(dos); dos.connect(g.limpia, 0); dos.connect(g.cruda, 1); mu = new Audio(); mu.loop = true; mu.preload = 'auto'; ctx.createMediaElementSource(mu).connect(g.musica); g.sube.connect(g.fx);
    for (const k of ['limpia', 'cruda', 'musica', 'fx']) g[k].connect(g.todo); g.todo.connect(tope); tope.connect(g.fuera); g.fuera.connect(ctx.destination); aplica(); return ctx.resume();
  }
  const suave = (p, x, t = .015) => p.setTargetAtTime(x, ctx.currentTime, t);
  function aplica() {
    if (!ctx || !Q) return; suave(g.limpia.gain, +Q.limpia); suave(g.cruda.gain, +!Q.limpia); suave(g.fuera.gain, +!mudo);
    const u = Q.musica ? Q.musica.ruta || '/cancion/' + encodeURIComponent(Q.musica.file) : ''; if (u != toca) { toca = u; if (u) { mu.src = u; if (corre) cuadra(true) } else mu.pause() } nivel();
    /* lo que aún no ha sonado se vuelve a colocar */
    for (const [k, s] of hechos) if (s.t > ctx.currentTime + .01) { try { s.o.stop() } catch {} hechos.delete(k) } if (corre) mete();
  }
  const cuando = () => video.currentTime * F;
  function nivel() { if (!Q) return; const n = lim(Math.floor(cuando()), 0, curva.length - 1), h = (Q.musica?.hush || []).some(([a, b]) => n >= a && n < b); suave(g.musica.gain, Q.musica ? curva[n] * Q.sube : 0, h ? .003 : .015); suave(g.sube.gain, +!h, h ? .003 : .001) }
  function cuadra(ya) { if (!Q?.musica || !mu.src) return; const t = (Q.musica.from_s || 0) + tiempo(video.currentTime), d = mu.duration || Q.dura || 1e9, x = t % d; if (ya || Math.abs(mu.currentTime - x) > .15) mu.currentTime = x; if (corre && mu.paused) mu.play().catch(() => {}) }
  function mete() {
    const ahora = cuando(), T = ctx.currentTime;
    for (const s of Q.fx) { const b = sonido(s.file); if (!b.b) continue; const r = 2 ** ((s.pitch || 0) / 12), en = (s.at + .3 - ahora) / F, ini = en - b.pico / r, k = s.at + s.file; if (hechos.has(k) || ini > .35 || en < 0) continue;
      const o = ctx.createBufferSource(), v = ctx.createGain(); o.buffer = b.b; o.playbackRate.value = r; v.gain.value = db(s.gain_db) * b.g; o.connect(v); v.connect(clases[s.file] == 'golpe' ? g.fx : g.sube); o.start(T + Math.max(0, ini), Math.max(0, -ini) * r); hechos.set(k, { o, t: T + ini }); o.onended = () => hechos.get(k)?.o == o && hechos.delete(k) }
  }
  const calla = () => { for (const s of hechos.values()) try { s.o.stop() } catch {} hechos.clear() };
  const para = () => { corre = false; clearInterval(reloj); if (!ctx) return; mu.pause(); calla() };
  const va = () => { if (!ctx) return; corre = true; calla(); cuadra(true); clearInterval(reloj); let k = 0; reloj = setInterval(() => { nivel(); mete(); if (++k % 20 == 0) cuadra() }, 25) };
  video.addEventListener('playing', va); for (const e of ['pause', 'waiting', 'ended']) video.addEventListener(e, para); video.addEventListener('seeking', () => ctx && calla()); video.addEventListener('seeked', () => corre && cuadra(true));
  return {
    abre, suena: () => !!ctx, get mudo() { return mudo }, set mudo(x) { mudo = x; if (ctx) suave(g.fuera.gain, +!x) },
    cierra() { para(); ctx?.close(); if (mu) mu.removeAttribute('src') },
    /* P: {events, music, N, habla, limpia, lufs de la canción, dura, agacha, quiero} */
    pon(P) { const m = P.music?.enabled !== false && P.music; Q = { musica: m || null, limpia: P.limpia, dura: P.dura, sube: m ? db(P.quiero - (P.lufs ?? -9) + (m.gain_db || 0)) : 0, fx: P.events.filter(e => e.enabled !== false).flatMap(e => e.sfx || []) }; curva = sobre(Math.max(1, P.N), P.habla, P.agacha, m?.hush || []); Q.fx.forEach(s => sonido(s.file)); aplica() },
    /* los sonidos de verdad, con su onda, para el arco */
    arco(E, nombre) {
      const R = [], libre = [0, 0]; for (const s of E.filter(e => e.enabled !== false).flatMap(e => e.sfx || []).sort((a, b) => a.at - b.at)) { const b = sonido(s.file); if (!b.env) continue; const r = 2 ** ((s.pitch || 0) / 12), v = b.env, x = Math.max(...v), q = v.findIndex(y => y > x * .06), z = v.findLastIndex(y => y > x * .06), t = i => s.at + (i / 100 - b.pico) / r * F, de = t(q), a = t(z), o = v.slice(q, z + 1), k = Math.min(60, o.length), fila = de >= libre[0] ? 0 : 1; libre[fila] = Math.max(a, de + 5);
        R.push({ de, a: Math.max(a, de + 3), nombre: nombre(clases[s.file]), nota: '', fila, onda: Array.from({ length: k }, (_, i) => Math.max(...o.slice(Math.floor(i * o.length / k), Math.max(Math.floor(i * o.length / k) + 1, Math.floor((i + 1) * o.length / k)))) / x) }) } return R }
  };
}
