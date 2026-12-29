'use strict';
/* The Linnet: a small WebGL 2 viewer. The model carries its light in pictures (baked in Blender),
   so there is nothing to compute per frame, and it only draws when something changes. */
const $ = s => document.querySelector(s), app = $('#app'), canvas = $('#view');
const still = matchMedia('(prefers-reduced-motion: reduce)'), wide = matchMedia('(min-width:1000px) and (min-height:620px)');
const rad = d => d * Math.PI / 180, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, ease = t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2;
const turn = (a, b) => { const d = ((b - a + 180) % 360 + 360) % 360 - 180; return a + d; };
const say = t => { $('#say').textContent = t; };
let toast = 0; const tell = (t, hold) => { const h = $('#hint'); say(t); h.textContent = t; h.classList.add('on'); clearTimeout(toast); if (!hold) toast = setTimeout(() => h.classList.remove('on'), 3800); };

const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: 'high-performance' });
if (!gl) { $('#load-text').textContent = 'This browser cannot show 3D (WebGL 2 is off).'; throw new Error('no webgl2'); }
const aniso = gl.getExtension('EXT_texture_filter_anisotropic'), small = Math.min(screen.width, screen.height) < 760 || (navigator.deviceMemory || 8) <= 4 || gl.getParameter(gl.MAX_TEXTURE_SIZE) < 4096;

/* ---- programs */
function program(vs, fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, '#version 300 es\nprecision highp float;\n' + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); }
  return { p, u };
}
const solid = program(`layout(location=0) in vec3 a; layout(location=1) in vec2 b; uniform mat4 m; uniform vec4 o; uniform float lift; out vec2 uv;
void main(){ uv=vec2(b.x,1.-b.y); gl_Position=m*vec4(a*o.w+o.xyz+vec3(0,0,lift),1.); }`,
`in vec2 uv; uniform sampler2D day,dusk; uniform float k,fade; uniform vec4 flat_; out vec4 c;
float dots(vec2 p){ p=floor(p); return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
void main(){ if(fade<.999&&dots(gl_FragCoord.xy)>=fade) discard; if(flat_.a>0.){ c=vec4(flat_.rgb*flat_.a,flat_.a); return; }
vec3 a=texture(day,uv).rgb; if(k>0.) a=mix(a,texture(dusk,uv).rgb,k); c=vec4(a,1.); }`);
const round = program(`out vec2 q; void main(){ q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.; gl_Position=vec4(q,0.,1.); }`,
`in vec2 q; uniform sampler2D a,b; uniform float k,fade; uniform vec3 f,r,u; uniform vec2 t; out vec4 c;
vec3 look(sampler2D s,vec3 d){ return textureLod(s,vec2(.5+atan(d.x,d.y)/6.28318531,.5-asin(clamp(d.z,-1.,1.))/3.14159265),0.).rgb; }
void main(){ vec3 d=normalize(f+q.x*t.x*r+q.y*t.y*u); vec3 x=look(a,d); if(k>0.) x=mix(x,look(b,d),k); c=vec4(x*fade,fade); }`);
const none = gl.createVertexArray();

/* ---- loading */
let total = 0, got = 0; const bar = $('#bar');
async function grab(url, size, count) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!count || !r.body) { const b = await r.blob(); if (count) { got += size; bar.style.transform = `scaleX(${clamp(got / total, 0, 1)})`; } return b; }
  const rd = r.body.getReader(), parts = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; got += value.length; bar.style.transform = `scaleX(${clamp(got / total, 0, 1)})`; }
  return new Blob(parts, { type: r.headers.get('content-type') || '' });
}
async function picture(url, size, count, mips) {
  const b = await grab(url, size, count), im = await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, gl.RGB, gl.UNSIGNED_BYTE, im); im.close();
  const P = (k, v) => gl.texParameteri(gl.TEXTURE_2D, k, v); P(gl.TEXTURE_WRAP_S, mips ? gl.CLAMP_TO_EDGE : gl.REPEAT); P(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); P(gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  if (mips) { gl.generateMipmap(gl.TEXTURE_2D); P(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); P(gl.TEXTURE_MAX_LEVEL, 3); if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 4); } else P(gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  return t;
}
async function mesh(url, m, size) {
  const q = atob(JSON.parse(await (await grab(url, size, !['gf', 'ff'].some(n => url.endsWith(`/${n}.json`)))).text())), u8 = new Uint8Array(q.length); for (let i = 0; i < q.length; i++) u8[i] = q.charCodeAt(i); const b = u8.buffer, va = gl.createVertexArray(); gl.bindVertexArray(va);
  const v = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, v); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(b, 0, m.v * 12), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 8, 0); gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_SHORT, true, 4, m.v * 8);
  const i = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(b, m.v * 12), gl.STATIC_DRAW); gl.bindVertexArray(null);
  return { va, n: m.t * 3, o: [...m.lo, m.s] };
}

/* ---- state */
const PARTS = [['site', 'site', 0], ['gf_ext', 'ext', 0], ['gf', 'gf', 0], ['ff_ext', 'ext', 1], ['ff', 'ff', 1], ['roof', 'ext', 2], ['gf_glass', '', 0], ['ff_glass', '', 1]];
const M = {}, T = { day: {}, dusk: {} };
let D, view = 'house', level = 'house', light = 'day', shown = 'day', k = 0, room = null, busy = false, dirty = false, W = 1, H = 1, px = 1, touched = false;
const lift = [0, 0, 0];                                                  // how far each storey has been taken off, 0 to 1
const orbit = { az: 34, el: 21, zoom: 1, tx: 4.38, ty: 3.0, tz: 2.9 }, cam = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, fov: 34 }, spin = { a: 0, b: 0 };
const pano = { a: null, b: null, k: 0, fade: 0, key: '' }, cache = new Map();
const need = () => { if (!dirty) { dirty = true; requestAnimationFrame(frame); } };
const anims = new Set();
function run(ms, f) {
  if (still.matches) ms = 1;
  return new Promise(ok => { const a = { t: performance.now(), ms, f, ok }; anims.add(a); need(); });
}

/* ---- camera */
const FOV = 34;
function orbitCam() {
  app.classList.toggle('near', orbit.zoom < .8);
  const a = W / H, sv = rad(FOV) / 2, sh = Math.atan(Math.tan(sv) * a * (wide.matches ? (W - 336) / W : 1)), fit = (level === 'house' ? 7.9 : 6.1) / Math.sin(Math.min(sv, sh)) * (a < 1 ? .80 : .92), d = fit * orbit.zoom, e = rad(orbit.el), z = rad(orbit.az);
  return { x: orbit.tx + d * Math.cos(e) * Math.sin(z), y: orbit.ty - d * Math.cos(e) * Math.cos(z), z: orbit.tz + d * Math.sin(e), yaw: -orbit.az, pitch: -orbit.el, fov: FOV };
}
const insideFov = () => clamp((W < H ? 92 : 68) * inside.zoom, 34, 100), inside = { zoom: 1 };
let mat = new Float32Array(16), ax = {};
function setCam() {
  const y = rad(cam.yaw), p = rad(cam.pitch), f = [Math.sin(y) * Math.cos(p), Math.cos(y) * Math.cos(p), Math.sin(p)], r = [Math.cos(y), -Math.sin(y), 0], u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]], t = Math.tan(rad(cam.fov) / 2), a = W / H, n = .05, F = 220;
  const s = view === 'house' ? shift.now : [shift.now[0] * (1 - fly), shift.now[1] * (1 - fly)], P = [1 / (t * a), 1 / t, -(F + n) / (F - n), -2 * F * n / (F - n)], e = [cam.x, cam.y, cam.z], dot = (q, w) => q[0] * w[0] + q[1] * w[1] + q[2] * w[2], tr = [-dot(r, e), -dot(u, e), dot(f, e)];
  for (let c = 0; c < 4; c++) { const X = c < 3 ? r[c] : tr[0], Y = c < 3 ? u[c] : tr[1], Z = c < 3 ? -f[c] : tr[2], L = c < 3 ? 0 : 1; mat[c * 4] = P[0] * X - s[0] * Z; mat[c * 4 + 1] = P[1] * Y - s[1] * Z; mat[c * 4 + 2] = P[2] * Z + P[3] * L; mat[c * 4 + 3] = -Z; }
  ax = { f, r, u, t: [t * a, t] };
}
let fly = 0; const shift = { now: [0, 0] };
function aim() { shift.now = wide.matches ? [-336 / W, 0] : [0, W < H ? .07 : 0]; }
function project(x, y, z) { const m = mat, w = m[3] * x + m[7] * y + m[11] * z + m[15]; return w < .05 ? null : [((m[0] * x + m[4] * y + m[8] * z + m[12]) / w * .5 + .5) * W, (.5 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w * .5) * H]; }

/* ---- drawing */
function resize() { px = Math.min(devicePixelRatio || 1, small ? 2 : 2); W = app.clientWidth; H = app.clientHeight; const w = Math.round(W * px), h = Math.round(H * px); if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } aim(); if (view === 'house' && !busy) Object.assign(cam, orbitCam()); else if (view === 'room' && !busy) cam.fov = insideFov(); need(); }
function frame(now) {
  dirty = false; let more = false;
  for (const a of anims) { const t = clamp((now - a.t) / a.ms, 0, 1); a.f(t); if (t >= 1) { anims.delete(a); a.ok(); } else more = true; }
  if (Math.abs(spin.a) + Math.abs(spin.b) > .01 && !held.size) { move(spin.a, spin.b); spin.a *= .92; spin.b *= .92; more = true; }
  if (view === 'house' && !busy) Object.assign(cam, orbitCam());
  draw(); if (more || anims.size) need();
}
function draw() {
  if (!D) return; setCam(); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  if (pano.fade < 1) {
    gl.useProgram(solid.p); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); const u = solid.u; gl.uniformMatrix4fv(u.m, false, mat); gl.uniform1i(u.day, 0); gl.uniform1i(u.dusk, 1);
    for (const [n, tex, l] of PARTS) {
      const m = M[n]; if (!m) continue; const q = lift[l], f = 1 - clamp((q - .35) / .6, 0, 1); if (f <= 0) continue;
      gl.uniform1f(u.lift, q * q * (l === 2 ? 4.2 : 3.4)); gl.uniform1f(u.fade, f); gl.uniform4fv(u.o, m.o);
      if (tex) { const a = T.day[tex], b = T.dusk[tex]; if (!a && !b) continue; gl.uniform4f(u.flat_, 0, 0, 0, 0); gl.uniform1f(u.k, a ? (b ? k : 0) : 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, b || a); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a || b); }
      else { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.uniform4f(u.flat_, mix(.60, 1, k), mix(.71, .72, k), mix(.80, .38, k), mix(.30, .34 * (1 - lift[2]), k)); }
      gl.bindVertexArray(m.va); gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_INT, 0);
    }
    gl.depthMask(true);
  }
  if (pano.fade > 0 && pano.a) {
    gl.useProgram(round.p); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); const u = round.u; gl.uniform1i(u.a, 0); gl.uniform1i(u.b, 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, pano.b || pano.a); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, pano.a);
    gl.uniform1f(u.k, pano.b ? pano.k : 0); gl.uniform1f(u.fade, pano.fade); gl.uniform3fv(u.f, ax.f); gl.uniform3fv(u.r, ax.r); gl.uniform3fv(u.u, ax.u); gl.uniform2fv(u.t, ax.t); gl.bindVertexArray(none); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  gl.bindVertexArray(null); place(); if (view === 'room') cone();
}

/* ---- pins: room names on an open floor, doors inside a room */
let pins = [];
function setPins() {
  const box = $('#pins'); box.textContent = ''; pins = [];
  if (view === 'house' && level !== 'house') for (const v of D.views) { if (v.floor !== (level === 'gf' ? 0 : 1) || !v.pin || !has(v.id, 'day')) continue; add(v.id, v.pin, v.short, v.size, false); }
  if (view === 'room') for (const l of D.links[room.id]) { if (!has(l.to, 'day')) continue; const v = byId[l.to]; add(l.to, l.at, l.label || v.short, '', true); }
  function add(id, at, name, size, go) { const b = document.createElement('button'); b.type = 'button'; b.className = 'pin' + (go ? ' go' : ''); b.innerHTML = '<b></b>' + (go ? '<i></i>' : ''); const s = b.firstChild; s.textContent = name; if (size) { const e = document.createElement('small'); e.textContent = size; s.append(e); } b.setAttribute('aria-label', (go ? 'Go to: ' : 'Stand in: ') + name + (size ? ', ' + size : '')); b.onclick = () => enter(id, go); box.append(b); pins.push({ b, at, go, w: b.offsetWidth, h: b.offsetHeight }); }
}
function place() {
  const L = []; for (const p of pins) { const q = busy ? null : project(...p.at); p.q = q; if (!q || q[0] < -80 || q[0] > W + 80 || q[1] < -80 || q[1] > H + 80) { p.b.style.visibility = 'hidden'; continue; } p.b.style.visibility = ''; L.push({ p, x: q[0], y: q[1] - (p.go ? p.h / 2 : 0) }); }
  for (let n = 0; n < 6; n++) for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j], ox = (a.p.w + b.p.w) / 2 + 4 - Math.abs(a.x - b.x), oy = (a.p.h + b.p.h) / 2 + 2 - Math.abs(a.y - b.y); if (ox > 0 && oy > 0) { if (a.p.go || oy <= ox) { const s = a.y <= b.y ? -1 : 1; a.y += s * oy / 2; b.y -= s * oy / 2; } else { const s = a.x <= b.x ? -1 : 1; a.x += s * ox / 2; b.x -= s * ox / 2; } } }
  for (const l of L) l.p.b.style.transform = `translate(${(l.x - l.p.w / 2).toFixed(1)}px,${(l.y - l.p.h / 2).toFixed(1)}px)`;
}

/* ---- plan in the corner */
const mx = x => (x - 4.3825) * 100 + 480, my = y => 360 - (y - 3.145) * 100;
function setMap() {
  const s = $('#map-svg'), NS = 'http://www.w3.org/2000/svg', el = (t, a, p) => { const e = document.createElementNS(NS, t); for (const n in a) e.setAttribute(n, a[n]); p.append(e); return e; }; s.textContent = ''; $('#map-img').src = `img/plan-${room.floor ? 'ff' : 'gf'}.webp`; el('path', { id: 'cone' }, s);
  for (const v of D.views) if (v.floor === room.floor && !v.out && has(v.id, 'day')) { const g = el('g', { class: 'spot', role: 'button', tabindex: 0, 'aria-label': 'Stand in: ' + v.title, 'aria-current': v.id === room.id }, s); el('circle', { class: 'hit', cx: mx(v.pos[0]), cy: my(v.pos[1]), r: 72 }, g); el('circle', { class: 'dot', cx: mx(v.pos[0]), cy: my(v.pos[1]), r: 19 }, g); g.onclick = () => { $('#map').classList.remove('big'); enter(v.id); }; g.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); enter(v.id); } }; }
}
function cone() { const c = $('#cone'); if (!c || !room) return; const h = Math.atan(ax.t[0]), a = rad(cam.yaw), x = mx(room.pos[0]), y = my(room.pos[1]), R = 165, p = q => `${(x + R * Math.sin(q)).toFixed(1)} ${(y - R * Math.cos(q)).toFixed(1)}`; c.setAttribute('d', room.out ? '' : `M${x} ${y}L${p(a - h)}A${R} ${R} 0 0 1 ${p(a + h)}Z`); }
// on a phone the first tap makes the plan big, the second one picks a spot (or closes it)
$('#map').addEventListener('click', e => { if (wide.matches) return; const m = $('#map'); if (!m.classList.contains('big')) { m.classList.add('big'); e.stopPropagation(); } else if (!e.target.closest('.spot')) m.classList.remove('big'); }, true);

/* ---- open the house */
let byId = {}, liftRun = 0;
const has = (id, l) => !(D.soon || []).includes(`${id}-${l}`);        // rooms whose pictures are not made yet
function setLevel(l, quick) {
  level = l; app.dataset.level = l; for (const b of $('#stack').children) b.setAttribute('aria-pressed', b.dataset.level === l);
  const to = l === 'house' ? [0, 0, 0] : l === 'ff' ? [0, 0, 1] : [0, 1, 1], from = [...lift], o = { ...orbit }, me = ++liftRun, up = to[2] > from[2] || to[1] > from[1];
  const goal = l === 'house' ? { el: Math.min(o.el, 24), tz: 2.9, zoom: 1 } : { el: clamp(o.el, 48, 80), tz: l === 'ff' ? 3.2 : .6, zoom: 1 }; if (l !== 'house' && o.el > 80) goal.el = 88; above.textContent = goal.el > 80 ? 'Tilt' : 'From above';
  return run(quick ? 1 : 1000, t => { if (me !== liftRun) return; const e = ease(t); for (let i = 1; i < 3; i++) { const d = up ? (i === 2 ? 0 : .22) : (i === 1 ? 0 : .22), q = to[1] === from[1] || to[2] === from[2] ? e : ease(clamp((t - d) / .78, 0, 1)); lift[i] = mix(from[i], to[i], q); } if (view === 'house' && !quick) for (const n in goal) orbit[n] = mix(o[n], goal[n], e); else if (view === 'house') Object.assign(orbit, goal); });
}
// the inside of the house loads after the outside. Anything that shows it waits for that, then goes ahead by itself; a failed load is tried again on the next tap
let fetchRooms = null, roomsLoad = null, want = null;
const loadRooms = () => roomsLoad || (roomsLoad = fetchRooms().then(() => { window.roomsReady = true; need(); }, e => { roomsLoad = null; throw e; }));
function whenRooms(go) {
  if (window.roomsReady) { want = null; return false; } want = go; touched = true; tell('Loading the rooms', true);
  loadRooms().then(() => { if (want === go) { want = null; $('#hint').classList.remove('on'); go(); } }, () => { if (want === go) { want = null; tell('The rooms did not load. Tap again.'); } }); return true;
}
function level_(l) { if (busy) return; if (l === 'house') want = null; else if (whenRooms(() => level_(l))) return; clearTimeout(toast); touched = true; $('#hint').classList.remove('on'); spin.a = spin.b = 0; const p = setLevel(l); setPins(); url(l === 'house' ? '' : l === 'ff' ? 'first-floor' : 'ground-floor'); say({ house: 'Whole house', ff: 'First floor open', gf: 'Ground floor open' }[l]); return p; }
for (const b of $('#stack').children) b.onclick = () => level_(b.dataset.level);
const above = $('#above'); above.onclick = () => { spin.a = spin.b = 0; const down = orbit.el < 80, o = { ...orbit }, el = down ? 88 : 52, az = down ? turn(o.az, Math.round(o.az / 90) * 90) : o.az; above.textContent = down ? 'Tilt' : 'From above'; run(700, t => { const e = ease(t); orbit.el = mix(o.el, el, e); orbit.az = mix(o.az, az, e); orbit.zoom = mix(o.zoom, down ? 1.02 : 1, e); }); };

/* ---- step inside */
async function getPano(id, l, full) {
  const key = `${id}-${l}${full ? '' : '-s'}`; if (cache.has(key)) { const v = cache.get(key); cache.delete(key); cache.set(key, v); return v; }
  const p = picture(`img/360/${key}.webp`, 0, false, false); cache.set(key, p); p.catch(() => cache.delete(key));
  const big = [...cache.keys()].filter(q => !q.endsWith('-s')); if (big.length > (small ? 3 : 6)) for (const q of big.slice(0, -(small ? 3 : 6))) { const t = await cache.get(q).catch(() => null); if (t && t !== pano.a && t !== pano.b) { cache.delete(q); gl.deleteTexture(t); } }
  return p;
}
let ticket = 0;
async function fadeTo(tex, ms) { if (pano.a === tex) return; if (!pano.a || pano.fade === 0) { pano.a = tex; pano.b = null; pano.k = 0; need(); return; } pano.b = tex; const me = tex; await run(ms, t => { if (pano.b === me) pano.k = t; }); if (pano.b === me) { pano.a = me; pano.b = null; pano.k = 0; need(); } }
async function sharpen(me) { try { const t = await getPano(room.id, light, true); if (me === ticket) await fadeTo(t, 260); } catch { say('The sharp picture did not load.'); } }
async function enter(id, walk) {
  const v = byId[id]; if (!v || (busy && view !== 'room')) return; if (room === v && view === 'room') return; if (!has(id, 'day')) { tell(`${v.title} is not ready yet.`); return; } if (!v.out && whenRooms(() => enter(id, walk))) { app.classList.remove('rooms-open'); getPano(id, light, false).catch(() => {}); return; } if (v.out) want = null; if (!has(id, light)) setLight('day'); touched = true; $('#hint').classList.remove('on'); spin.a = spin.b = 0; app.classList.remove('rooms-open'); $('#map').classList.remove('big'); const me = ++ticket, first = view !== 'room', soft = getPano(id, light, false); soft.catch(() => {}); inside.zoom = 1;
  if (first) {
    busy = true; view = 'fly'; app.dataset.view = 'fly'; place(); setLevel(v.floor ? 'ff' : v.out ? 'house' : 'gf'); const a = { ...cam }, yaw = turn(a.yaw, v.yaw), fov = insideFov(); room = v; let tex = null; soft.then(t => { tex = t; }).catch(() => {});
    await run(1500, t => { const e = ease(t), q = 1 - (1 - e) ** 1.6; fly = e; cam.x = mix(a.x, v.pos[0], q); cam.y = mix(a.y, v.pos[1], q); cam.z = mix(a.z, v.pos[2], e); cam.yaw = mix(a.yaw, yaw, e); cam.pitch = mix(a.pitch, v.pitch, ease(clamp((t - .25) / .75, 0, 1))); cam.fov = mix(a.fov, fov, e); });
    try { tex = tex || await soft; } catch { failed(); return; } pano.a = tex; pano.b = null; pano.k = 0; await run(420, t => { pano.fade = t; }); fly = 1; busy = false; view = 'room';
  } else {
    let tex; try { tex = await soft; } catch { tell('That room did not load. Try again.'); return; } if (me !== ticket) return; room = v; const y = cam.yaw, to = walk ? y : turn(y, v.yaw), p0 = cam.pitch, p1 = walk ? p0 : v.pitch, fov = cam.fov;
    pins.forEach(p => { p.b.style.visibility = 'hidden'; }); busy = true; if (!walk) { cam.yaw = to; cam.pitch = p1; pano.a = tex; pano.b = null; pano.k = 0; } else { await run(380, t => { cam.fov = fov * (1 - .14 * Math.sin(t * Math.PI / 2)); pano.b = tex; pano.k = ease(t); }); pano.a = tex; pano.b = null; pano.k = 0; } cam.fov = insideFov(); Object.assign(cam, { x: v.pos[0], y: v.pos[1], z: v.pos[2] }); lift[1] = v.floor || v.out ? 0 : 1; lift[2] = v.out ? 0 : 1; level = v.out ? 'house' : v.floor ? 'ff' : 'gf'; app.dataset.level = level; busy = false;
  }
  app.dataset.view = 'room'; $('#inside').hidden = false; $('#room-title').textContent = v.title; $('#room-size').textContent = v.size || (v.out ? 'Outside' : 'Part of the kitchen'); const L = D.views.filter(q => has(q.id, 'day')), n = L[(L.indexOf(v) + 1) % L.length]; const b = $('#next'); b.textContent = `Next: ${n.short}`; b.onclick = () => enter(n.id); $('#map').hidden = !!v.out; for (const q of $('#room-list').querySelectorAll('button')) q.setAttribute('aria-current', q.dataset.id === id); canvas.setAttribute('aria-label', `360 view of ${v.title}. Drag or use the arrow keys to look around.`);
  if (first) $('#room-title').focus({ preventScroll: true }); say(`${v.title}${v.size ? ', ' + v.size : ''}`); setPins(); if (!v.out) setMap(); url(id); need(); sharpen(me); getPano(n.id, light, false).catch(() => {});
}
function failed() { busy = false; pano.fade = 0; fly = 0; room = null; view = 'house'; Object.assign(orbit, level === 'house' ? { el: 21, tz: 2.9, zoom: 1 } : { el: 52, tz: level === 'ff' ? 3.2 : .6, zoom: 1 }); url(level === 'house' ? '' : level === 'ff' ? 'first-floor' : 'ground-floor'); app.dataset.view = 'house'; tell('That room did not load. Try again.'); setPins(); need(); }
async function leave(l) {
  if (busy || view !== 'room') return; busy = true; ++ticket; const v = room; pins.forEach(p => { p.b.style.visibility = 'hidden'; }); $('#inside').hidden = true; setLevel(window.roomsReady ? l || (v.out ? 'house' : v.floor ? 'ff' : 'gf') : 'house', true); orbit.el = level === 'house' ? 21 : 52; orbit.zoom = 1; orbit.tz = level === 'house' ? 2.9 : level === 'ff' ? 3.2 : .6; const a = { ...cam }; view = 'fly'; app.dataset.view = 'fly'; orbit.az = -turn(-orbit.az, a.yaw) ; orbit.az = clamp(((orbit.az + 180) % 360 + 360) % 360 - 180, -70, 70); const o = orbitCam(), yaw = turn(a.yaw, o.yaw);
  await run(300, t => { pano.fade = 1 - t; }); await run(1200, t => { const e = ease(t); fly = 1 - e; cam.x = mix(a.x, o.x, e); cam.y = mix(a.y, o.y, e); cam.z = mix(a.z, o.z, 1 - (1 - e) ** 1.6); cam.yaw = mix(a.yaw, yaw, e); cam.pitch = mix(a.pitch, o.pitch, e); cam.fov = mix(a.fov, o.fov, e); });
  fly = 0; busy = false; view = 'house'; room = null; app.dataset.view = 'house'; for (const q of $('#room-list').querySelectorAll('button')) q.removeAttribute('aria-current'); canvas.setAttribute('aria-label', '3D model of the house. Drag to turn, pinch or scroll to zoom, arrow keys also turn it.'); setPins(); url(level === 'house' ? '' : level === 'ff' ? 'first-floor' : 'ground-floor'); canvas.focus({ preventScroll: true }); need();
}
$('#back').onclick = () => leave(); $('#enter').onclick = () => enter(level === 'ff' && has('landing', 'day') ? 'landing' : 'hall');
$('#open-rooms').onclick = () => { app.classList.add('rooms-open'); $('#open-rooms').setAttribute('aria-expanded', 'true'); $('#close-rooms').focus(); };
const shut = () => { app.classList.remove('rooms-open'); $('#open-rooms').setAttribute('aria-expanded', 'false'); }; $('#close-rooms').onclick = () => { shut(); (view === 'room' ? $('#rooms-2') : $('#open-rooms')).focus(); };

/* ---- day and dusk */
async function loadLight(l, count, n = ['ext', 'site', 'gf', 'ff']) { await Promise.all(n.map(async q => { if (!T[l][q]) { T[l][q] = await picture(`img/${q}-${l}-${small ? 2048 : 4096}.webp`, D.bytes[`${q}-${l}-${small ? 2048 : 4096}`], count, true); need(); } })); }
async function setLight(l) {
  if (l === light) return; if (view === 'room' && room && !has(room.id, l)) { tell('Evening pictures of the rooms are not ready yet.'); return; } light = l; for (const b of $('#light').children) b.setAttribute('aria-pressed', b.dataset.light === l); const me = l; say(l === 'day' ? 'Daytime' : 'Dusk');
  try { if (view === 'room') { const t = await getPano(room.id, l, false); if (light !== me) return; app.dataset.light = l; await fadeTo(t, 650); sharpen(ticket); await loadLight(l); if (light === me) k = l === 'dusk' ? 1 : 0; need(); return; }
    $('#light').setAttribute('aria-busy', 'true'); await loadLight(l); if (light !== me) return; app.dataset.light = l; const a = k, b = l === 'dusk' ? 1 : 0; await run(900, t => { k = mix(a, b, ease(t)); }); } catch { tell('The other light did not load. Try again.'); light = l === 'day' ? 'dusk' : 'day'; for (const b of $('#light').children) b.setAttribute('aria-pressed', b.dataset.light === light); } finally { $('#light').removeAttribute('aria-busy'); }
}
for (const b of $('#light').children) b.onclick = () => setLight(b.dataset.light);

/* ---- hands on */
const held = new Map(); let pinch = 0, mid = null;
function move(dx, dy) {
  if (busy) return; if (view === 'room') { const s = cam.fov / H; cam.yaw -= dx * s; cam.pitch = clamp(cam.pitch + dy * s, -78, 78); } else if (view === 'house') { orbit.az -= dx * .32; orbit.el = clamp(orbit.el + dy * .24, 7, 88); above.textContent = orbit.el > 80 ? 'Tilt' : 'From above'; }
}
function zoom(f) { if (busy) return; if (view === 'room') { inside.zoom = clamp(inside.zoom * f, .5, 1.25); cam.fov = insideFov(); } else orbit.zoom = clamp(orbit.zoom * f, .42, 1.7); need(); }
canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); held.set(e.pointerId, [e.clientX, e.clientY]); spin.a = spin.b = 0; pinch = 0; mid = null; canvas.classList.add('held'); $('#hint').classList.remove('on'); touched = true; if (!wide.matches) { shut(); $('#map').classList.remove('big'); } });
canvas.addEventListener('pointermove', e => {
  const p = held.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; held.set(e.pointerId, [e.clientX, e.clientY]);
  if (held.size === 1) { if (e.buttons === 2 || e.shiftKey) slide(dx, dy); else { move(dx, dy); spin.a = dx * .7 + spin.a * .3; spin.b = dy * .7 + spin.b * .3; } }
  else { const [a, b] = [...held.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (pinch) zoom(pinch / d); if (mid) slide(c[0] - mid[0], c[1] - mid[1]); pinch = d; mid = c; }
  need();
});
function slide(dx, dy) { if (view !== 'house' || busy) return; const s = .018 * orbit.zoom, a = rad(orbit.az); orbit.tx = clamp(orbit.tx - (dx * Math.cos(a) + dy * Math.sin(a)) * s, 0, 8.8); orbit.ty = clamp(orbit.ty - (dx * Math.sin(a) - dy * Math.cos(a)) * s, -1, 8); }
const up = e => { held.delete(e.pointerId); pinch = 0; mid = null; if (!held.size) { canvas.classList.remove('held'); if (still.matches) spin.a = spin.b = 0; need(); } };
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { e.preventDefault(); touched = true; zoom(Math.exp(clamp(e.deltaY, -120, 120) * (e.ctrlKey ? .008 : .0014))); }, { passive: false });
addEventListener('keydown', e => {
  if ($('#about').open) return; if (e.key === 'Escape') { if (app.classList.contains('rooms-open')) shut(); else if (view === 'room') leave(); return; }
  if (document.activeElement !== canvas && document.activeElement !== $('#room-title')) return; const s = { ArrowLeft: [36, 0], ArrowRight: [-36, 0], ArrowUp: [0, 30], ArrowDown: [0, -30] }[e.key]; if (s) { e.preventDefault(); touched = true; move(s[0], view === 'house' ? s[1] : s[1]); need(); } else if (e.key === '+' || e.key === '=') zoom(.9); else if (e.key === '-') zoom(1.11);
});
const full = $('#full'); full.hidden = !document.fullscreenEnabled || small; document.addEventListener('fullscreenchange', () => { full.textContent = document.fullscreenElement ? 'Leave full screen' : 'Full screen'; });
full.onclick = () => { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(() => {}); };
$('#rooms-2').onclick = () => { if (app.classList.toggle('rooms-open')) $('#close-rooms').focus(); };
$('#demo').onclick = $('#open-about').onclick = () => $('#about').showModal(); $('#close-about').onclick = () => $('#about').close(); $('#about').onclick = e => { if (e.target === $('#about')) $('#about').close(); };

/* ---- address */
let mine = ''; function url(h) { if (location.hash.slice(1) === h) return; mine = h; try { if (h) location.hash = h; else history.pushState(null, '', location.pathname + location.search); } catch { /* no address bar here */ } }
function read() { const h = location.hash.slice(1); if (h === mine && h) { mine = ''; return; } mine = ''; const l = { '': 'house', 'first-floor': 'ff', 'ground-floor': 'gf' }[h]; if (l) { if (view === 'room') leave(l); else if (l !== level) level_(l); } else if (byId[h]) enter(h); }
addEventListener('hashchange', read); addEventListener('popstate', () => { if (!location.hash) read(); });

/* ---- start */
function lists() {
  const box = $('#room-list'); for (const [f, t] of [[0, 'Ground floor'], [1, 'First floor'], [2, 'Outside']]) { const h = document.createElement('h3'); h.textContent = t; box.append(h); for (const v of D.views) { if ((v.out ? 2 : v.floor) !== f || v.second) continue; const b = document.createElement('button'); b.type = 'button'; b.dataset.id = v.id; const a = document.createElement('span'), c = document.createElement('span'); a.textContent = v.title; c.textContent = v.size || ''; if (!has(v.id, 'day')) { c.textContent = 'Soon'; b.disabled = true; } b.append(a, c); b.onclick = () => enter(v.id); box.append(b); } }
  $('#evidence').innerHTML = D.evidence.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td></tr>`).join('');
}
(async () => {
  try {
    resize(); addEventListener('resize', resize); new ResizeObserver(resize).observe(app);
    D = await (await fetch('house.json')).json(); byId = Object.fromEntries(D.views.map(v => [v.id, v])); lists(); app.dataset.level = 'house';
    const q = small ? 2048 : 4096, rooms = ['gf', 'ff'], shell = Object.keys(D.meshes).filter(n => !rooms.includes(n)), part = async n => { M[n] = await mesh(`model/${n}.json`, D.meshes[n], D.bytes[n]); need(); };
    // the outside first, so the house stands there after a third of the download; the rooms follow while you look at it
    total = shell.reduce((s, n) => s + D.bytes[n], 0) + ['ext', 'site'].reduce((s, n) => s + D.bytes[`${n}-day-${q}`], 0);
    await Promise.all([...shell.map(part), loadLight('day', true, ['ext', 'site'])]); fetchRooms = () => Promise.all([...rooms.map(part), loadLight('day', false, rooms)]); const inner = loadRooms(); inner.catch(() => {});
    $('#load').classList.add('done'); Object.assign(cam, orbitCam()); need(); window.ready = true;
    if (location.hash) read(); else { const z = orbit.az; if (!still.matches) run(2600, t => { if (!touched) orbit.az = z + 26 * (1 - t) ** 3; }).then(() => { if (!touched) $('#hint').classList.add('on'); }); else $('#hint').classList.add('on'); }
    const idle = window.requestIdleCallback || (f => setTimeout(f, 1500)); if (!(navigator.connection && navigator.connection.saveData)) inner.then(() => setTimeout(() => idle(() => { loadLight('dusk').catch(() => {}); getPano('hall', 'day', false).catch(() => {}); }), 1200)).catch(() => {});
  } catch (e) { console.error(e); $('#load-text').textContent = 'The house did not load. Reload the page to try again.'; }
})();
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); location.reload(); });
