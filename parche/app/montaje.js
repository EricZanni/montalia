/* Vídeo con preguntas y Podcast en directo. Dibuja el plan sobre una copia ligera ya cortada, con las mismas cuentas que motor/montar.py,
motor/letras.py, motor/movimiento.py y motor/plan.py: si se cambia algo en un lado, hay que cambiarlo en el otro. */
import { oido } from '/oido.js';
export const F = 30;
const lim = (x, a, b) => Math.min(b, Math.max(a, x)), sigue = x => !x.off, lienzo = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c };

/* ---------- cuentas del plan ---------- */
export const palabrasDe = t => t.split(/\s+/).filter(Boolean);
export const totalDe = (B, R) => B.D + (B.tipo == 'podcast' ? R.final.trim() ? 3.2 : .6 : R.final.trim() ? 2 : .5);
export const duraTitulo = (B, R, L) => R.titulo.trim() ? L.titulo.dura || Math.min(2.6, B.D * .6) : 0;
export function huecos(B, L) {
  const G = B.frases, R = [];
  for (const i of [...new Set(L.fuera)].sort((a, b) => a - b)) { if (!G[i]) continue;
    const a = Math.max(i ? G[i - 1].b : 0, G[i].a - .05), b = Math.min(i + 1 == G.length ? B.D : G[i + 1].a, G[i].b + .05), u = R.at(-1);
    if (u && a - u[1] < .25) u[1] = b; else R.push([a > .25 ? a : 0, b]) }
  if (R.length && B.D - R.at(-1)[1] < .25) R.at(-1)[1] = B.D;
  return R.map(q => q.map(x => Math.round(x * F) / F));
}
export const salida = (t, H) => t - H.reduce((s, [a, b]) => a < t ? s + Math.min(t, b) - a : s, 0);
export function turnos(B, R, L, hay) {
  const T = totalDe(B, R), X = L.fotos.filter(f => sigue(f) && hay.has(f.img) && f.b > f.a).sort((a, b) => a.a - b.a), S = []; let q = 0;
  X.forEach((f, i) => { let a = Math.max(q, f.a), b = Math.min(f.b, X[i + 1]?.a ?? 1e9); if (b >= B.D - .05) b = T; if (b - a < .1) return; if (a - q > .04) S.push([q, a, null]); else a = q; S.push([a, b, f.img]); q = b });
  if (q < T) S.push([q, T, null]); return S;
}
const encaja = (w, h, W, H, como) => { const llena = como == 'llenar' || (w > h) != (H > W), e = Math[llena ? 'max' : 'min'](W / w, H / h); return { llena, x: (W - w * e) / 2, y: (H - h * e) / 2, w: w * e, h: h * e } };

/* ---------- movimiento ---------- */
const curva = (x1, y1, x2, y2) => { const X = [], Y = []; for (let i = 0; i < 200; i++) { const s = i / 199, e = (a, b) => 3 * (1 - s) ** 2 * s * a + 3 * (1 - s) * s * s * b + s ** 3; X.push(e(x1, x2)); Y.push(e(y1, y2)) } return u => { if (u <= 0) return 0; if (u >= 1) return 1; const i = X.findIndex(x => x >= u), k = (u - X[i - 1]) / (X[i] - X[i - 1] || 1); return Y[i - 1] + (Y[i] - Y[i - 1]) * k } };
const llega = curva(.23, 1, .32, 1), cruza = curva(.77, 0, .175, 1);
const muelle = t => { if (t <= 0) return 0; const f = .5, w = 2 * Math.PI / .42, d = w * Math.sqrt(1 - f * f); return 1 - Math.exp(-f * w * t) * (Math.cos(d * t) + f * w / d * Math.sin(d * t)) };
const TEXTOS = { quieta: 0, suave: .45, rebote: .6, enfoque: .4, persiana: .5, letras: 0, rotulador: .45 }, CAMBIOS = { corte: 0, fundido: 10, desliza: 14, cortina: 14, acerca: 12 };
const cascada = (N, tipo, edad) => { let s = 0; return N.map((n, i) => { if (tipo == 'quieta') return edad; if (tipo == 'letras') { const r = edad - s / 30; s += n; return r } return edad - .075 * (1 - .85 ** i) / .15 }) };

/* desenfoque en tres pasadas: el filtro del navegador no está en todos */
function borra(c, sigma, resta = 0, por = 1) {
  const g = c.getContext('2d', { willReadFrequently: true }), w = c.width, h = c.height, I = g.getImageData(0, 0, w, h), D = I.data, r = Math.max(1, Math.round((Math.sqrt(4 * sigma * sigma + 1) - 1) / 2)), n = 2 * r + 1; let A = new Float32Array(w * h * 3), B = new Float32Array(A.length);
  for (let i = 0, j = 0; i < D.length; i += 4) { A[j++] = D[i]; A[j++] = D[i + 1]; A[j++] = D[i + 2] }
  const pasa = (X, Y, largo, filas, salto, entre) => { for (let f = 0; f < filas; f++) for (let k = 0; k < 3; k++) { const o = f * entre + k, en = i => X[o + (i < 0 ? 0 : i >= largo ? largo - 1 : i) * salto]; let s = 0; for (let i = -r; i <= r; i++) s += en(i); for (let i = 0; i < largo; i++) { Y[o + i * salto] = s / n; s += en(i + r + 1) - en(i - r) } } };
  for (let v = 0; v < 3; v++) { pasa(A, B, w, h, 3, w * 3); pasa(B, A, h, w, w * 3, 3) }
  for (let i = 0, j = 0; i < D.length; i += 4) { for (let k = 0; k < 3; k++) D[i + k] = A[j++] * por - resta; D[i + 3] = 255 } g.putImageData(I, 0, 0); return c;
}

/* ---------- el aspecto de la imagen: la misma tabla de color que da el filtro del vídeo final ---------- */
function tinte() {
  const c = lienzo(2, 2), g = c.getContext('webgl', { preserveDrawingBuffer: true, premultipliedAlpha: false }); if (!g) return null;
  const sh = (t, s) => { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); return x }, p = g.createProgram();
  g.attachShader(p, sh(g.VERTEX_SHADER, 'attribute vec2 a;varying vec2 u;void main(){u=a*vec2(.5,-.5)+.5;gl_Position=vec4(a,0.,1.);}'));
  g.attachShader(p, sh(g.FRAGMENT_SHADER, 'precision highp float;varying vec2 u;uniform sampler2D f,l;vec3 t(vec3 c,float b){return texture2D(l,vec2((b*32.+c.r*31.+.5)/1024.,(c.g*31.+.5)/32.)).rgb;}void main(){vec3 c=texture2D(f,u).rgb;float b=c.b*31.,i=min(floor(b),30.);gl_FragColor=vec4(mix(t(c,i),t(c,i+1.),b-i),1.);}'));
  g.linkProgram(p); g.useProgram(p); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(p, 0, 'a'); g.vertexAttribPointer(g.getAttribLocation(p, 'a'), 2, g.FLOAT, false, 0, 0);
  g.uniform1i(g.getUniformLocation(p, 'f'), 0); g.uniform1i(g.getUniformLocation(p, 'l'), 1);
  const tex = (n, x) => { const t = g.createTexture(); g.activeTexture(g.TEXTURE0 + n); g.bindTexture(g.TEXTURE_2D, t); for (const [k, v] of [[g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_MIN_FILTER, x], [g.TEXTURE_MAG_FILTER, x]]) g.texParameteri(g.TEXTURE_2D, k, v); return t };
  tex(0, g.LINEAR); tex(1, g.LINEAR); g.pixelStorei(g.UNPACK_COLORSPACE_CONVERSION_WEBGL, g.NONE); let puesta = null;
  return { pasa(de, tabla) { if (c.width != de.width || c.height != de.height) { c.width = de.width; c.height = de.height; g.viewport(0, 0, c.width, c.height) }
    if (puesta != tabla) { puesta = tabla; g.activeTexture(g.TEXTURE1); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, tabla) }
    g.activeTexture(g.TEXTURE0); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, de); g.drawArrays(g.TRIANGLES, 0, 3); return c }, cierra() { g.getExtension('WEBGL_lose_context')?.loseContext() } };
}

/* ---------- letras ---------- */
const regla = lienzo(1, 1).getContext('2d');
const letra = (l, fuerte, px) => `${grosor(l, fuerte)} ${px}px "${fuerte ? 'G' : 'M'}-${l}"`;
const llenas = z => Math.max(8, Math.trunc(z));
class Rotulo {
  constructor(palabras, { l, tam, ancho, color, marcas = [], vivo, fuerte = true, caja, sombra = true, lineas = 2, may, anim, escala = 1, met }) {
    const P = palabras.map((p, i) => ({ p: may ? p.toUpperCase() : p, k: !!vivo && !!marcas[i], n: p.length })); let z = tam * (fuerte ? LETRAS[l][5] : 1), L; const mide = s => regla.measureText(s).width;
    for (;;) { regla.font = letra(l, fuerte, llenas(z)); const hueco = mide(' '); L = [[]]; let x = 0; for (const p of P) { const a = mide(p.p); if (L.at(-1).length && x + a > ancho) { L.push([]); x = 0 } L.at(-1).push({ ...p, x, a }); x += a + hueco } if (L.length <= lineas && Math.max(...L.map(q => q.at(-1).x + q.at(-1).a)) <= ancho || z < 22) break; z *= .95 }
    if (escala != 1) { z *= escala; regla.font = letra(l, fuerte, llenas(z)); const hueco = mide(' '); for (const q of L) { let x = 0; for (const p of q) { p.a = mide(p.p); p.x = x; x += p.a + hueco } } }
    const px = llenas(z), largos = L.map(q => q.at(-1).x + q.at(-1).a), alto = z * 1.14, [as, de] = met; Object.assign(this, { px, z, alto, m: Math.trunc(z * .4) + 2, caja, sombra: sombra && !caja, anim, color, vivo, font: regla.font, N: P.map(p => p.n), w: Math.max(...largos), h: alto * L.length });
    this.P = L.flatMap((q, i) => q.map(p => ({ ...p, x: p.x - largos[i] / 2, y: (i - L.length / 2) * alto, marca: p.k && anim == 'rotulador', bordes: anim == 'letras' ? [...p.p].map((_, j) => mide([...p.p].slice(0, j + 1).join(''))) : null }))); this.base = alto / 2 + (as - de) / 2 * px;
    if (caja) { this.w += z * .8; this.h += z * .4 }
  }
  cabe(x, y, W, H) { const a = this.w / 2 + 32, b = this.h / 2 + 32; return [Math.min(Math.max(x, a), Math.max(a, W - a)), Math.min(Math.max(y, b), Math.max(b, H - b))] }
  edades(e) { return this.caja && this.anim != 'letras' ? this.P.map(() => e) : cascada(this.N, this.anim, e) }
  pinta(g, e, cx, cy, fuerza, E) {
    const { z, alto, m, anim } = this; g.save(); g.font = this.font; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    if (this.caja) { g.globalAlpha = fuerza * (anim == 'quieta' ? 1 : lim(Math.max(...E) / .12 + .15, 0, 1)); g.fillStyle = 'rgb(17,17,20)'; g.beginPath(); g.roundRect(cx - this.w / 2, cy - this.h / 2, this.w, this.h, z * .3); g.fill() }
    this.P.forEach((p, i) => { const edad = E[i], x = cx + p.x, y = cy + p.y; if (edad < 0) return; g.save(); let f = fuerza; const dura = TEXTOS[anim];
      const corta = (a, b, c, d) => { g.beginPath(); g.rect(a, b, c, d); g.clip() };
      if (anim == 'letras') { const k = Math.trunc(edad * 30) + 1; if (k < p.bordes.length) corta(x - m, y - m, m + p.bordes[k - 1], alto + 2 * m) }
      else if (edad < dura) { const q = llega(edad / dura), ve = Math.min(1, edad / .12 + .15);
        if (anim == 'rebote') { const s = .78 + .22 * muelle(edad), a = x + p.a / 2, b = y + alto / 2; g.transform(s, 0, 0, s, a * (1 - s), b * (1 - s)); f *= ve }
        else if (anim == 'enfoque') { const s = (1 - q) * alto * .16; if (s > .4 && 'filter' in g) g.filter = `blur(${s * e}px)`; f *= ve }
        else if (anim == 'persiana') { corta(x - m, y - m - alto, p.a + 2 * m, 2 * alto + m + m * q); g.translate(0, (1 - q) * alto) }
        else if (p.marca) corta(x - m, y - m, (p.a + 2 * m) * q, alto + 2 * m)
        else { g.translate(0, (1 - q) * alto * .3); f *= ve } }
      g.globalAlpha = f;
      if (p.marca) { const d = z * .13; g.fillStyle = this.vivo; g.beginPath(); g.roundRect(x - d, y + alto * .06, p.a + 2 * d, alto * .91, z * .1); g.fill(); g.fillStyle = seLee(this.vivo) }
      else { if (this.sombra) { g.shadowColor = 'rgba(0,0,0,.86)'; g.shadowBlur = z * .14 * e } g.fillStyle = p.k ? this.vivo : this.color }
      g.fillText(p.p, x, y + this.base); g.restore() }); g.restore();
  }
}
const TAM = { video: { grande: [118, 1], limpio: [86, 0], caja: [82, 1], palabra: [150, 1] }, podcast: { grande: [92, 1], limpio: [62, 0], caja: [58, 1], palabra: [132, 1] } };
const par = x => x % 1 == .5 ? 2 * Math.round(x / 2) : Math.round(x);      /* redondea como Python */
const sinSignos = p => p.replace(/^[.,;:…"«»()]+|[.,;:…"«»()]+$/g, '') || p;

/* marco: donde se dibuja. q: {ruta, base, letras, niveles, clases, aviso, dato: () => ({p, R, L, musica})} */
export async function montaje(marco, { ruta, base: B, letras, niveles, clases, aviso, dato }) {
  const POD = B.tipo == 'podcast', video = document.createElement('video'), C = lienzo(2, 2), marcas = lienzo(2, 2), g = C.getContext('2d'), mg = marcas.getContext('2d'), a1 = lienzo(2, 2), a2 = lienzo(2, 2), mini = lienzo(2, 2);
  Object.assign(video, { src: ruta + B.directo, playsInline: true, preload: 'auto', className: 'fuente' }); marcas.className = 'marcas'; marcas.tabIndex = 0; marcas.setAttribute('role', 'img');
  const dile = (k, ...a) => aviso[k]?.(...a), V = { n: 0, sel: null, tapa: false, video }, rot = new Map(), img = new Map(), tablas = new Map(), col = tinte(); let W = 0, H = 0, e = 1, muerto = false, d, X, cajas = [], coge = null, guia = false, sucio = false;
  const carga = (u, m = img) => { if (!m.has(u)) { const i = new Image(); i.onload = () => { i.lista = true; cambia() }; i.src = u; m.set(u, i) } const i = m.get(u); return i.lista ? i : null };

  /* todo lo que solo cambia al tocar algo */
  function rehaz() {
    d = dato(); const { p, R, L } = d, H0 = huecos(B, L); [W, H] = R.formato == 'vertical' ? [1080, 1920] : [1920, 1080]; marco.style.aspectRatio = `${W}/${H}`;
    X = { H: H0, T: totalDe(B, R), tit: duraTitulo(B, R, L), vert: H > W, pasa: CAMBIOS[R.cambio], viva: R.animacion == 'rotulador' ? R.color : aclara(R.color), sobre: seLee(R.color), subs: L.subs.filter(s => sigue(s) && !s.libre && R.subtitulos).sort((a, b) => a.a - b.a), libres: L.subs.filter(s => sigue(s) && s.libre), luces: L.fx.filter(x => x.luz && sigue(x)).map(x => Math.round(x.t * F)), barbilla: 0 };
    X.dura = salida(X.T, H0); rot.clear();
    if (POD) { X.tur = turnos(B, R, L, new Set(p.imagenes.map(m => m.id))); X.portada = p.imagenes.find(m => m.portada)?.id; X.zoom = { ninguno: 0, tranquilos: .05, vivos: .13 }[R.zooms] }
    else B.trozos.forEach(t => { const q = encaja(t.w, t.h, W, H, R.encaje); t.q = q; t.centro = t.cara ? [q.x + t.cara[0] * q.w, q.y + t.cara[1] * q.h] : [W / 2, H * .42]; if (t.cara) X.barbilla = Math.max(X.barbilla, (q.y + t.cara[2] * q.h) / H) });
    const m = d.musica, hablan = B.hablan; video.volume = m && !hablan ? .355 : 1;
    V.oido.pon({ music: m && { file: m.archivo, ruta: m.ruta, from_s: L.desde, gain_db: L.musica_db }, N: Math.round(X.T * F), habla: [], agacha: 0, limpia: hablan && R.limpia, lufs: m?.lufs, dura: m?.dura, quiero: d.nivel, events: [{ sfx: L.fx.filter(x => !x.luz && sigue(x)).map(x => ({ file: x.f, at: x.t * F - .3, pitch: x.st, gain_db: 20 * Math.log10(Math.max(x.v, 1e-4)) })) }] });
  }
  function medida() { const w = Math.max(2, Math.round(marco.clientWidth * Math.min(2, devicePixelRatio || 1))), h = Math.round(w * H / W); if (C.width != w || C.height != h) for (const c of [C, marcas, a1, a2]) { c.width = w; c.height = h } e = w / W }

  /* ---------- vídeo ---------- */
  const tabla = r => r == 'natural' ? null : carga(`/miradas/${r}.png`, tablas);
  function zoom(n) { const P = d.L.planos; let i = P.findLastIndex(c => c.a <= n); if (i < 0) i = 0; const c = P[i], de = (c, n) => c.off ? 1 : c.z + c.mas * (n - c.a) / Math.max(1, c.b - c.a); let z = de(c, n); if (c.suave && i && n - c.a < 8) { const q = de(P[i - 1], c.a); z = q + (z - q) * (1 - (1 - (n - c.a + 1) / 8) ** 3) } return [z, c.cx != null ? [c.cx * W, c.cy * H] : B.trozos[c.s].centro] }
  function clip(c, src, sx, sy, t, n) {
    const x = c.getContext('2d'), [z, [cx, cy]] = zoom(n), q = t.q; x.setTransform(e * z, 0, 0, e * z, cx * (1 - z) * e, cy * (1 - z) * e); x.imageSmoothingQuality = 'high';
    if (!q.llena) { mini.width = W / 8; mini.height = H / 8; const m = mini.getContext('2d', { willReadFrequently: true }), k = Math.max(mini.width / t.w, mini.height / t.h); m.drawImage(src, sx, sy, t.w, t.h, (mini.width - t.w * k) / 2, (mini.height - t.h * k) / 2, t.w * k, t.h * k); x.drawImage(borra(mini, 6, 26.7), 0, 0, W, H) }
    x.drawImage(src, sx, sy, t.w, t.h, q.x, q.y, q.w, q.h) }
  function fondoVideo(n) {
    const S = B.trozos, u = Math.min(n, Math.round(B.D * F) - 1), i = Math.max(0, S.findLastIndex(t => t.n0 <= u)), t = S[i], k = u - t.n0; if (video.readyState < 2) return false; clip(a1, video, t.x, t.y, t, u); let c = a1;
    if (S[i + 1]?.nuevo && X.pasa) carga(`${ruta}corte-${i + 1}.jpg?${B.sello}`);
    const pasa = Math.min(X.pasa, t.n), v = t.nuevo && n == u && k < pasa && carga(`${ruta}corte-${i}.jpg?${B.sello}`); if (v) { clip(a2, v, 0, 0, S[i - 1], t.n0 - 1); g.setTransform(1, 0, 0, 1, 0, 0); cambio(a2, a1, (k + 1) / pasa); const x = a1.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(C, 0, 0) }
    const l = tabla(d.R.mirada); if (l && col) c = col.pasa(a1, l); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.drawImage(c, 0, 0); return true }
  function cambio(viejo, nuevo, u) { const w = C.width, h = C.height, t = d.R.cambio; g.globalAlpha = 1; if (t == 'corte' || u >= 1) return g.drawImage(nuevo, 0, 0);
    if (t == 'desliza' || t == 'cortina') { const x = Math.round(w * (1 - cruza(u))); if (t == 'desliza') { g.drawImage(viejo, x - w, 0); g.drawImage(nuevo, x, 0) } else { g.drawImage(nuevo, 0, 0); if (x) g.drawImage(viejo, 0, 0, x, h, 0, 0, x, h) } return }
    const q = llega(u), pon = (c, z) => g.drawImage(c, w * (1 - z) / 2, h * (1 - z) / 2, w * z, h * z), a = t == 'acerca'; pon(viejo, a ? 1 + .14 * q : 1); g.globalAlpha = q; pon(nuevo, a ? 1 + .1 * (1 - q) : 1); g.globalAlpha = 1 }

  /* ---------- podcast ---------- */
  const cubre = (x, i, w, h) => { const k = Math.max(w / i.width, h / i.height); x.drawImage(i, (w - i.width * k) / 2, (h - i.height * k) / 2, i.width * k, i.height * k) };
  function foto(x, id, llena, u) { const i = carga(`${ruta}img-${id}.jpg`), z = 1 + X.zoom * u; x.setTransform(e, 0, 0, e, 0, 0); x.imageSmoothingQuality = 'high'; x.fillStyle = '#101415'; x.fillRect(0, 0, W, H); if (!i) return;
    if (llena) { x.save(); x.transform(z, 0, 0, z, W * (1 - z) / 2, H * (1 - z) / 2); cubre(x, i, W, H); x.restore(); return }
    let [mw, mh, cy] = X.vert ? [W * .88, H * .52, H * .4] : [W * .8, H * .72, H * .43]; if (!d.R.subtitulos) { mh *= 1.12; cy = H * .5 } const k = Math.min(mw / i.width, mh / i.height), w = Math.max(2, Math.round(i.width * k)), h = Math.max(2, Math.round(i.height * k)), x0 = Math.floor((W - w) / 2), y0 = Math.trunc(cy - h / 2), r = Math.trunc(Math.min(w, h, 560) * .06), s = [W, H, d.R.subtitulos].join();
    if (i.sello != s) { i.sello = s; const b = lienzo(W / 8, H / 8); cubre(b.getContext('2d', { willReadFrequently: true }), i, b.width, b.height); borra(b, 7, 0, .5); const o = lienzo(W / 4, H / 4), q = o.getContext('2d', { willReadFrequently: true }); q.fillStyle = '#fff'; q.fillRect(0, 0, o.width, o.height); q.fillStyle = `rgb(${[115, 115, 115]})`; q.fillRect(x0 / 4, y0 / 4 + 6, w / 4, h / 4); borra(o, 9); q.globalCompositeOperation = 'multiply'; q.imageSmoothingQuality = 'high'; q.drawImage(b, 0, 0, o.width, o.height); i.fondo = o }
    x.drawImage(i.fondo, 0, 0, W, H); x.save(); x.beginPath(); x.roundRect(x0, y0, w, h, r); x.clip(); x.transform(z, 0, 0, z, (x0 + w / 2) * (1 - z), (y0 + h / 2) * (1 - z)); x.drawImage(i, x0, y0, w, h); x.restore() }
  function pantalla(c, k, t) {
    const x = c.getContext('2d'), [a, b, i] = X.tur[k], u = X.zoom ? lim((t - a) / Math.max(6, Math.min(b - a, 20)), 0, 1) : 0; x.globalAlpha = 1; if (i) return foto(x, i, d.R.encaje == 'llenar', u); const por = X.portada;
    if (por) { foto(x, por, true, u); const v = x.createLinearGradient(0, H * .5, 0, H); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.65)'); x.fillStyle = v; x.fillRect(0, H * .5, W, H * .5) } else { x.setTransform(e, 0, 0, e, 0, 0); x.fillStyle = d.R.color; x.fillRect(0, 0, W, H) }
    const [n, paso] = X.vert ? [25, 30] : [41, 32], cy = H * (por ? X.vert ? .64 : .72 : X.vert ? .56 : .64), m = n >> 1; x.strokeStyle = por ? '#fff' : X.sobre; x.lineWidth = 12; x.lineCap = 'round'; x.beginPath();
    for (let j = 0; j < n; j++) { const v = B.voz[lim(Math.trunc(t * F) - Math.abs(j - m), 0, B.voz.length - 1)] / 100 * (1 - Math.abs(j - m) / n), l = 7 + v * 120, q = W / 2 + (j - m) * paso; x.moveTo(q, cy - l / 2); x.lineTo(q, cy + l / 2) } x.stroke() }
  function fondoPodcast(n) { const t = n / F; let k = X.tur.findIndex(q => t < q[1]); if (k < 0) k = X.tur.length - 1; X.k = k; for (const q of [k - 1, k + 1, k + 2, k + 3]) if (X.tur[q]?.[2]) carga(`${ruta}img-${X.tur[q][2]}.jpg`); const j = n - Math.round(X.tur[k][0] * F); pantalla(a1, k, t); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; if (k && j >= 0 && j < X.pasa) { pantalla(a2, k - 1, t); cambio(a2, a1, (j + 1) / X.pasa) } else g.drawImage(a1, 0, 0); return true }

  /* ---------- textos ---------- */
  const comun = () => ({ l: d.R.letra, may: d.R.mayusculas, anim: d.R.animacion });
  function haz(k, f) { if (!rot.has(k)) { if (rot.size > 60) rot.clear(); rot.set(k, f()) } return rot.get(k) }
  const pon = (r, s, x, y) => [r, ...r.cabe(s.x != null ? s.x * W : x, s.y != null ? s.y * H : y, W, H)];
  function sub(s) {
    const color = POD && X.tur[X.k][2] == null && !X.portada; return haz(s.id + color, () => { const R = d.R, est = R.subestilo, [tam, f] = TAM[B.tipo][est], caja = est == 'caja', liso = color && !caja, ln = POD ? est == 'limpio' || caja ? 2 : 1 : X.vert && est != 'palabra' ? 2 : 1;
      const r = new Rotulo(s.w.map(w => R.signos ? w.p : sinSignos(w.p)), { ...comun(), tam: tam * (POD && X.vert ? 1.05 : 1), ancho: W * (POD ? .86 : X.vert ? .84 : .7), color: liso ? X.sobre : '#FFFFFF', marcas: s.w.map(w => R.destacar && w.k), vivo: liso ? null : X.viva, fuerte: !!f, caja, sombra: !liso, lineas: s.libre ? 3 : ln, escala: (s.z || 1) * R.tamano, met: letras[R.letra][f ? 0 : 1] });
      const [x, y] = R.sitio ? R.sitio.split(',').map(v => v / 100) : [.5, POD ? X.vert ? .755 : .885 : X.vert ? Math.min(.79, Math.max(.7, X.barbilla + .07)) : .85]; return pon(r, s, x * W, y * H) }) }
  function edades(s, r, t) { const R = d.R, ini = Math.max(s.a, !POD && !s.libre ? X.tit : 0); return POD || s.libre || r.caja || R.animacion == 'quieta' ? r.edades(t - ini + 1 / F) : s.w.map(w => t - Math.max(w.t - .1, ini) + 1 / F) }
  const titulo = () => haz('titulo', () => { const { R, L } = d, P = palabrasDe(R.titulo), k = P.length > 1 ? Math.max(1, par(P.length / 2)) : 0, met = letras[R.letra][0], z = L.titulo.z || 1;
    if (POD) return pon(new Rotulo(P, { ...comun(), tam: 122, ancho: W * .82, color: X.portada ? '#FFFFFF' : X.sobre, sombra: !!X.portada, lineas: 3, escala: z, met }), L.titulo, W / 2, H * (X.portada ? .5 : .36));
    const r = new Rotulo(P, { ...comun(), tam: 128, ancho: W * .84, color: '#FFFFFF', marcas: P.map((_, i) => i >= k), vivo: X.viva, lineas: 3, escala: z, met }); return pon(r, L.titulo, W / 2, Math.min(Math.max(.6, X.vert ? X.barbilla + .1 : 0) * H, H * .92 - r.h / 2)) });
  const cierre = () => haz('final', () => pon(new Rotulo(palabrasDe(d.R.final), { ...comun(), tam: POD ? 130 : 132, ancho: W * (POD ? .8 : .82), color: X.sobre, sombra: false, lineas: 3, escala: d.L.final.z || 1, met: letras[d.R.letra][0] }), d.L.final, W / 2, H / 2));
  const TIT = { id: 'titulo' }, FIN = { id: 'final' };

  function pinta(n = V.n) {
    if (muerto || !X) return; V.n = n; medida(); const { R } = d, t = n / F, t2 = salida(t, X.H), D = B.D; if (!(POD ? fondoPodcast(n) : fondoVideo(n))) return; cajas = []; g.setTransform(e, 0, 0, e, 0, 0);
    const dibuja = (q, id, r, f, E) => { r[0].pinta(g, e, r[1], r[2], f, E); cajas.push({ e: q, id, x: r[1], y: r[2], w: r[0].w, h: r[0].h }) };
    for (const q of X.luces) if (n >= q && n - q < 6) { g.fillStyle = `rgba(255,255,255,${.45 * (1 - (n - q) / 6)})`; g.fillRect(0, 0, W, H) }
    if (R.titulo.trim() && (POD ? X.tur[X.k][2] == null && (!X.portada || t2 < 5) : t2 < X.tit)) { const r = titulo(); dibuja(d.L.titulo, 'titulo', r, POD ? X.portada ? lim((5 - t2) * 2, 0, 1) : 1 : Math.min(1, (X.tit - t2) * 6), r[0].edades(t2 + 1 / F)) }
    if (t < D && (POD || t2 >= X.tit)) for (const s of X.subs) { if (s.a > t) break; if (t < s.b) { const r = sub(s); dibuja(s, s.id, r, 1, edades(s, r[0], t)) } }
    for (const s of X.libres) if (s.a <= t && t < s.b) { const r = sub(s); dibuja(s, s.id, r, 1, edades(s, r[0], t)) }
    if (R.final.trim() && t >= D) { cajas = []; g.globalAlpha = Math.min(1, (t - D) * (POD ? 4 : 5) + .1); g.fillStyle = R.color; g.fillRect(0, 0, W, H); g.globalAlpha = 1; const r = cierre(); dibuja(d.L.final, 'final', r, 1, r[0].edades(t - D)) }
    if (t2 > X.dura - .35) { g.fillStyle = `rgba(0,0,0,${lim(1 - (X.dura - t2) / .35, 0, 1)})`; g.fillRect(0, 0, W, H) }
    V.fuera = X.H.some(([a, b]) => t >= a - 1e-6 && t < b - 1e-6); if (V.fuera) { g.fillStyle = 'rgba(11,13,14,.72)'; g.fillRect(0, 0, W, H) }
    senala() }
  function senala() {
    mg.setTransform(e, 0, 0, e, 0, 0); mg.clearRect(0, 0, W, H); if (V.anda || V.tapa) return; const s = cajas.find(c => c.id == V.sel); if (guia) { mg.strokeStyle = '#fff'; mg.lineWidth = 2 / e * devicePixelRatio; mg.setLineDash([12, 12]); mg.beginPath(); mg.moveTo(W / 2, 0); mg.lineTo(W / 2, H); mg.stroke(); mg.setLineDash([]) }
    if (!s) return; const m = 14; mg.strokeStyle = '#22d0d6'; mg.lineWidth = 5; mg.strokeRect(s.x - s.w / 2 - m, s.y - s.h / 2 - m, s.w + 2 * m, s.h + 2 * m); mg.fillStyle = '#22d0d6'; mg.beginPath(); mg.arc(s.x + s.w / 2 + m, s.y + s.h / 2 + m, 20, 0, 7); mg.fill() }

  /* ---------- mover y cambiar de tamaño con el dedo o el ratón ---------- */
  const punto = v => { const r = marcas.getBoundingClientRect(); return [(v.clientX - r.left) / r.width * W, (v.clientY - r.top) / r.height * H] };
  const tirador = p => { const s = !V.anda && cajas.find(c => c.id == V.sel); return s && Math.hypot(p[0] - s.x - s.w / 2 - 14, p[1] - s.y - s.h / 2 - 14) < 48 ? s : null }, debajo = p => cajas.findLast(c => Math.abs(p[0] - c.x) < c.w / 2 + 24 && Math.abs(p[1] - c.y) < c.h / 2 + 24);
  const mete = (s, id, x, y) => { s.x = x / W; s.y = y / H; rot.clear(); pinta(); const c = cajas.find(c => c.id == id); if (c) { s.x = +(c.x / W).toFixed(4); s.y = +(c.y / H).toFixed(4) } };
  marcas.addEventListener('pointerdown', v => { if (v.button || V.tapa) return; const p = punto(v), t = tirador(p), c = t || debajo(p); marcas.setPointerCapture(v.pointerId); coge = { p, c: c && { ...c }, t: !!t, z: c?.e.z || 1, va: false }; if (c) { video.pause(); if (V.sel != c.id) { V.sel = c.id; dile('elige', c.id) } senala() } });
  marcas.addEventListener('pointermove', v => { const p = punto(v); if (!coge) { marcas.style.cursor = tirador(p) ? 'nwse-resize' : debajo(p) ? 'grab' : 'pointer'; return } const { c, t } = coge, dx = p[0] - coge.p[0], dy = p[1] - coge.p[1]; if (!c || !coge.va && Math.hypot(dx, dy) < 8) return; if (!coge.va) { coge.va = true; dile('empieza') }
    if (t) { c.e.z = +lim(coge.z * Math.hypot(p[0] - c.x, p[1] - c.y) / Math.max(40, Math.hypot(coge.p[0] - c.x, coge.p[1] - c.y)), .3, 4).toFixed(2); rot.clear(); pinta() }
    else { let x = c.x + dx; guia = Math.abs(x - W / 2) < W * .02; if (guia) x = W / 2; marcas.style.cursor = 'grabbing'; mete(c.e, c.id, x, c.y + dy) } dile('mueve', c.id) });
  marcas.addEventListener('lostpointercapture', () => { const q = coge; coge = null; guia = false; if (!q) return; pinta(); if (q.va) dile('acaba', q.c.id); else if (!q.c) dile('toca') });
  marcas.addEventListener('dblclick', v => { const c = debajo(punto(v)); if (c) dile('escribe', c.id) });
  marcas.addEventListener('keydown', v => { const q = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[v.key], c = q && cajas.find(c => c.id == V.sel); if (!c) return; v.preventDefault(); v.stopPropagation(); dile('empieza'); mete(c.e, c.id, c.x + q[0] * 10, c.y + q[1] * 10); dile('acaba', c.id) });

  /* ---------- el paso del tiempo ---------- */
  function paso(t) { const n = Math.floor(t * F + .02);
    if (!video.paused) { const h = X.H.find(([a, b]) => t >= a - .01 && t < b - .02); if (h && !video.seeking) { if (h[1] >= X.T - .1) { video.pause(); return } video.currentTime = h[1] + .001; return } if (n >= Math.round(X.T * F)) { video.pause(); video.currentTime = X.T - .5 / F; return } }
    if (video.seeking && !video.paused) return; pinta(Math.min(n, Math.round(X.T * F) - 1)); dile('pasa', V.n) }
  if (!POD && video.requestVideoFrameCallback) { const f = (_, m) => { if (muerto) return; paso(m.mediaTime); video.requestVideoFrameCallback(f) }; video.requestVideoFrameCallback(f) }
  else { const f = () => { if (!video.paused && !muerto) { paso(video.currentTime); requestAnimationFrame(f) } }; video.addEventListener('play', f) }
  video.addEventListener('seeked', () => video.paused && paso(video.currentTime)); video.addEventListener('loadeddata', () => paso(video.currentTime));
  for (const q of ['pause', 'play']) video.addEventListener(q, () => { senala(); dile('anda', !video.paused) });
  function cambia() { if (sucio || muerto || !X) return; sucio = true; requestAnimationFrame(() => { sucio = false; if (muerto) return; rehaz(); if (V.n > X.T * F - 1) V.ir(X.T - 1 / F); pinta() }) }
  Object.defineProperty(V, 'anda', { get: () => !video.paused });
  Object.assign(V, { pinta, cambia, huecos: () => X.H, total: () => X.T, dura: () => X.dura, salida: t => salida(t, X.H), caja: id => cajas.find(c => c.id == id),
    ir(t) { t = lim(t, 0, X.T - 1 / F); video.currentTime = (Math.round(t * F) + .5) / F; if (POD) paso((Math.round(t * F) + .5) / F) },
    async toca() { if (!video.paused) return video.pause(); await V.oido.abre(); if (video.currentTime >= X.T - 2 / F) video.currentTime = .01; return video.play().catch(() => {}) },
    cierra() { muerto = true; V.oido.cierra(); ojo.disconnect(); video.pause(); video.removeAttribute('src'); video.load(); col?.cierra() } });
  V.oido = oido(video, { niveles, clases, listo: () => {}, tiempo: t => X ? salida(t, X.H) : t });
  const ojo = new ResizeObserver(() => pinta()); marco.replaceChildren(video, C, marcas); ojo.observe(marco);
  await Promise.all([...document.fonts].filter(f => /^[GM]-/.test(f.family)).map(f => f.load().catch(() => {}))); rehaz(); pinta(0); return V;
}
