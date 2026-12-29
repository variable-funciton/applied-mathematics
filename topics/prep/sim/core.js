"use strict";
// 動かせる図の共通部品(外部のファイルを読みこまない)
const SIMS = [];
const COL = { ink: "#1b2430", sub: "#5b6675", grid: "#e3e7ec", axis: "#8a94a1", a: "#1463b8", b: "#c2410c", c: "#2f7d4f", fill: "rgba(20,99,184,.16)" };

function el(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === "html") e.innerHTML = v; else if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v);
  }
  for (const c of kids) e.append(c);
  return e;
}
const fmt = (v, d = 2) => { const s = (Math.abs(v) < 0.5 * 10 ** -d ? 0 : v).toFixed(d); return s.replace("-", "−"); };
const num = v => String(+v.toFixed(4)).replace("-", "−");
const frac = (a, b) => `<span class="fr"><span>${a}</span><span>${b}</span></span>`;
// 係数つきの項をつなぐ:terms([[1,"x"],[-2,"y"]]) → x − 2y
function terms(list) {
  let s = "";
  for (const [c, t] of list) {
    if (Math.abs(c) < 1e-9) continue;
    const m = Math.abs(c), body = (Math.abs(m - 1) < 1e-9 && t) ? t : num(m) + t;
    s += s ? (c < 0 ? " − " : " + ") + body : (c < 0 ? "−" : "") + body;
  }
  return s || "0";
}

let uid = 0;
function slider(box, label, min, max, step, val, fn) {
  const id = "s" + (++uid), out = el("output", { for: id }, num(val));
  const inp = el("input", { type: "range", id, min, max, step, value: val });
  const set = v => { inp.value = v; out.textContent = num(+inp.value); };
  inp.addEventListener("input", () => { out.textContent = num(+inp.value); fn(+inp.value); });
  const row = el("div", { class: "ctl" }, el("label", { for: id, html: label }), inp, out); box.append(row);
  return { get: () => +inp.value, set, show: v => { row.hidden = !v; } };
}
function choice(box, label, items, fn) {
  const id = "s" + (++uid), s = el("select", { id });
  items.forEach((t, i) => s.append(el("option", { value: i }, t)));
  s.addEventListener("change", () => fn(+s.value));
  box.append(el("div", { class: "ctl wide" }, el("label", { for: id }, label), s));
  return { get: () => +s.value, set: v => { s.value = v; } };
}
function check(box, label, val, fn) {
  const id = "s" + (++uid), c = el("input", { type: "checkbox", id });
  c.checked = val; c.addEventListener("change", () => fn(c.checked));
  box.append(el("div", { class: "chk" }, c, el("label", { for: id, html: label })));
  return { get: () => c.checked };
}
const button = (box, label, fn) => { const b = el("button", { type: "button", onclick: fn }, label); box.append(b); return b; };

// 再生ボタン。step(経過秒) が false を返すと止まる
function player(box, step) {
  let on = false, last = 0;
  const b = button(box, "▶ 再生", () => on ? stop() : start());
  function start() { on = true; b.textContent = "❚❚ 止める"; last = performance.now(); requestAnimationFrame(tick); }
  function stop() { on = false; b.textContent = "▶ 再生"; }
  function tick(t) {
    if (!on) return;
    if (!b.isConnected || b.offsetParent === null) return stop();
    const dt = Math.min(0.05, (t - last) / 1000); last = t;
    if (step(dt) === false) stop(); else requestAnimationFrame(tick);
  }
  return { stop, start };
}

// 座標平面。draw(p) は大きさが変わるたびに呼ばれる
class Plot {
  constructor(box, o, draw) {
    Object.assign(this, { x: [-1, 1], y: [-1, 1], ratio: 0.62, equal: false, axes: true, xl: "x", yl: "y", label: "図" }, o);
    this.cv = el("canvas", { role: "img", "aria-label": this.label });
    this.wrap = el("div", { class: "plot" }, this.cv); box.append(this.wrap);
    this.g = this.cv.getContext("2d"); this.draw = draw;
    new ResizeObserver(() => this.redraw()).observe(this.wrap);
  }
  redraw() {
    const w = this.wrap.clientWidth; if (!w) return;
    const h = Math.round(w * this.ratio), r = window.devicePixelRatio || 1;
    if (this.cv.width !== Math.round(w * r) || this.cv.height !== Math.round(h * r)) { this.cv.width = Math.round(w * r); this.cv.height = Math.round(h * r); this.cv.style.height = h + "px"; }
    this.w = w; this.h = h; this.g.setTransform(r, 0, 0, r, 0, 0); this.g.clearRect(0, 0, w, h);
    const m = this.axes ? 30 : 6;
    this.L = m; this.R = w - 10; this.T = 12; this.B = h - (this.axes ? 24 : 6);
    this.xr = [...this.x]; this.yr = [...this.y];
    if (this.equal) {                             // 縦と横の1目盛りを同じ長さにする
      const sx = (this.R - this.L) / (this.x[1] - this.x[0]), sy = (this.B - this.T) / (this.y[1] - this.y[0]), s = Math.min(sx, sy);
      const cx = (this.x[0] + this.x[1]) / 2, cy = (this.y[0] + this.y[1]) / 2, a = (this.R - this.L) / s / 2, b = (this.B - this.T) / s / 2;
      this.xr = [cx - a, cx + a]; this.yr = [cy - b, cy + b];
    }
    if (this.axes) this.frame();
    this.draw(this);
  }
  X(x) { return this.L + (x - this.xr[0]) / (this.xr[1] - this.xr[0]) * (this.R - this.L); }
  Y(y) { return this.B - (y - this.yr[0]) / (this.yr[1] - this.yr[0]) * (this.B - this.T); }
  inv(px, py) { return [this.xr[0] + (px - this.L) / (this.R - this.L) * (this.xr[1] - this.xr[0]), this.yr[0] + (this.B - py) / (this.B - this.T) * (this.yr[1] - this.yr[0])]; }
  frame() {
    const g = this.g, st = (r, n) => { const d = (r[1] - r[0]) / n, p = 10 ** Math.floor(Math.log10(d)), q = d / p; return p * (q < 1.5 ? 1 : q < 3.5 ? 2 : q < 7.5 ? 5 : 10); };
    g.font = "11px sans-serif"; g.lineWidth = 1;
    const sx = this.xt || st(this.xr, Math.max(4, this.w / 70)), sy = this.yt || st(this.yr, Math.max(3, this.h / 50));
    g.textAlign = "center"; g.textBaseline = "top";
    for (let i = Math.ceil(this.xr[0] / sx - 1e-9); i * sx <= this.xr[1] + 1e-9; i++) {
      const X = this.X(i * sx); g.strokeStyle = i ? COL.grid : COL.axis; g.beginPath(); g.moveTo(X, this.T); g.lineTo(X, this.B); g.stroke();
      g.fillStyle = COL.sub; g.fillText(this.xn ? this.xn(i) : num(i * sx), X, this.B + 5);
    }
    g.textAlign = "right"; g.textBaseline = "middle";
    for (let i = Math.ceil(this.yr[0] / sy - 1e-9); i * sy <= this.yr[1] + 1e-9; i++) {
      const Y = this.Y(i * sy); g.strokeStyle = i ? COL.grid : COL.axis; g.beginPath(); g.moveTo(this.L, Y); g.lineTo(this.R, Y); g.stroke();
      g.fillStyle = COL.sub; g.fillText(num(i * sy), this.L - 4, Y);
    }
    g.font = "italic 14px serif"; g.fillStyle = COL.ink; g.textAlign = "right"; g.textBaseline = "bottom"; g.lineWidth = 4; g.strokeStyle = "rgba(255,255,255,.9)"; g.strokeText(this.xl, this.R - 2, this.B - 2); g.fillText(this.xl, this.R - 2, this.B - 2);
    g.textAlign = "left"; g.textBaseline = "top"; g.strokeText(this.yl, this.L + 4, this.T); g.fillText(this.yl, this.L + 4, this.T);
  }
  clip(f) { const g = this.g; g.save(); g.beginPath(); g.rect(this.L, this.T, this.R - this.L, this.B - this.T); g.clip(); f(); g.restore(); }
  path(pts, o = {}) {
    const g = this.g; g.save(); g.lineWidth = o.w || 2; g.strokeStyle = o.c || COL.a; g.setLineDash(o.dash || []); g.lineJoin = "round"; g.beginPath();
    pts.forEach(([x, y], i) => i ? g.lineTo(this.X(x), this.Y(y)) : g.moveTo(this.X(x), this.Y(y)));
    if (o.fill) { g.closePath(); g.fillStyle = o.fill; g.fill(); }
    if (o.c !== "none") g.stroke(); g.restore();
  }
  fn(f, a, b, o) { const n = Math.max(200, this.w), p = []; for (let i = 0; i <= n; i++) { const x = a + (b - a) * i / n; p.push([x, f(x)]); } this.path(p, o); }
  dot(x, y, o = {}) { const g = this.g; g.beginPath(); g.arc(this.X(x), this.Y(y), o.r || 5, 0, 7); g.fillStyle = o.c || COL.b; g.fill(); g.lineWidth = 1.5; g.strokeStyle = "#fff"; g.stroke(); }
  arrow(x0, y0, x1, y1, o = {}) {
    const a = this.X(x0), b = this.Y(y0), c = this.X(x1), d = this.Y(y1), g = this.g, l = Math.hypot(c - a, d - b); if (l < 1) return;
    const k = Math.min(o.head || 10, l * 0.6), t = Math.atan2(d - b, c - a);
    g.strokeStyle = g.fillStyle = o.c || COL.a; g.lineWidth = o.w || 2.5; g.beginPath(); g.moveTo(a, b); g.lineTo(c - k * 0.7 * Math.cos(t), d - k * 0.7 * Math.sin(t)); g.stroke();
    g.beginPath(); g.moveTo(c, d); g.lineTo(c - k * Math.cos(t - 0.4), d - k * Math.sin(t - 0.4)); g.lineTo(c - k * Math.cos(t + 0.4), d - k * Math.sin(t + 0.4)); g.fill();
  }
  text(s, x, y, o = {}) { const g = this.g; g.font = o.font || "italic 15px serif"; g.textAlign = o.al || "left"; g.textBaseline = "middle"; g.lineWidth = 4; g.strokeStyle = "rgba(255,255,255,.9)"; const X = this.X(x) + (o.dx || 0), Y = this.Y(y) + (o.dy || 0); g.strokeText(s, X, Y); g.fillStyle = o.c || COL.ink; g.fillText(s, X, Y); }
  // 指やマウスで動かす:fn(x, y) に座標を渡す
  drag(fn, raw) {
    let on = false, lx = 0, ly = 0;
    const at = e => { const r = this.cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
    this.cv.style.touchAction = "none"; this.cv.style.cursor = "grab";
    this.cv.addEventListener("pointerdown", e => { on = true; this.cv.setPointerCapture(e.pointerId);[lx, ly] = at(e); if (!raw) fn(...this.inv(lx, ly)); });
    this.cv.addEventListener("pointermove", e => { if (!on) return; const [a, b] = at(e); raw ? fn(a - lx, b - ly) : fn(...this.inv(a, b)); lx = a; ly = b; });
    for (const n of ["pointerup", "pointercancel"]) this.cv.addEventListener(n, () => { on = false; });
  }
}

// 2次の行列の固有値
function eig2(a, b, c, d) {
  const tr = a + d, det = a * d - b * c, D = tr * tr - 4 * det;
  if (Math.abs(D) < 1e-9) return { D: 0, tr, det, re: [tr / 2, tr / 2], im: 0 };
  return D > 0 ? { D, tr, det, re: [(tr - Math.sqrt(D)) / 2, (tr + Math.sqrt(D)) / 2], im: 0 } : { D, tr, det, re: [tr / 2, tr / 2], im: Math.sqrt(-D) / 2 };
}
// 実数の固有値 l の固有ベクトル(大きさ1)。どのベクトルも固有ベクトルなら null
function eigvec(a, b, c, d, l) {
  let v = Math.hypot(a - l, b) > Math.hypot(c, d - l) ? [-b, a - l] : [-(d - l), c]; const n = Math.hypot(...v);
  return n < 1e-9 ? null : [v[0] / n, v[1] / n];
}
const eigText = e => e.im ? `${fmt(e.re[0])} ± ${fmt(e.im)}<i>i</i>` : e.D === 0 ? `${fmt(e.re[0])}(2重解)` : `${fmt(e.re[0])}，${fmt(e.re[1])}`;
// ルンゲ・クッタ法の1歩
function rk4(f, t, y, h) {
  const add = (u, v, s) => u.map((q, i) => q + s * v[i]), k1 = f(t, y), k2 = f(t + h / 2, add(y, k1, h / 2)), k3 = f(t + h / 2, add(y, k2, h / 2)), k4 = f(t + h, add(y, k3, h));
  return y.map((q, i) => q + h / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
}

// 標準正規分布の分布関数(ガウスの誤差関数の近似ではなく,シンプソンの公式で求める)
function simpson(f, a, b, n = 400) { const h = (b - a) / n; let s = f(a) + f(b); for (let i = 1; i < n; i++) s += f(a + i * h) * (i % 2 ? 4 : 2); return s * h / 3; }
const phi = z => Math.exp(-z * z / 2) / Math.sqrt(2 * Math.PI);
const Phi = z => z > 8 ? 1 : z < -8 ? 0 : 0.5 + simpson(phi, 0, z);
// π の有理数倍(k は π/12 の個数)を書く
function piText(k) {
  if (!k) return "0"; const s = k < 0 ? "−" : ""; k = Math.abs(k); let a = k, b = 12; for (const d of [2, 2, 3]) if (a % d === 0 && b % d === 0) { a /= d; b /= d; }
  const t = a === 1 ? "π" : a + "π"; return s + (b === 1 ? t : frac(t, b));
}

// 等高線 f(x, y) = z。skip(i, j) が真のますはとばす(破線にする)
function contour(q, f, z, o = {}) {
  const N = o.n || 80, [x0, x1] = q.xr, [y0, y1] = q.yr, hx = (x1 - x0) / N, hy = (y1 - y0) / N, G = [], g = q.g;
  for (let i = 0; i <= N; i++) { G.push([]); for (let j = 0; j <= N; j++) G[i].push(f(x0 + i * hx, y0 + j * hy) - z); }
  g.beginPath(); g.strokeStyle = o.c || COL.a; g.lineWidth = o.w || 1.5;
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    if (o.dash && (i + 2 * j) % 5 > 2) continue;
    const c = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], s = [];
    for (let k = 0; k < 4; k++) { const [a, b] = c[k], [u, v] = c[(k + 1) % 4], A = G[a][b], B = G[u][v]; if (A < 0 !== B < 0) { const w = A / (A - B); s.push([x0 + (a + (u - a) * w) * hx, y0 + (b + (v - b) * w) * hy]); } }
    for (let k = 0; k + 1 < s.length; k += 2) { g.moveTo(q.X(s[k][0]), q.Y(s[k][1])); g.lineTo(q.X(s[k + 1][0]), q.Y(s[k + 1][1])); }
  }
  g.stroke();
}
// 円板の上の曲面 z = f(x, y)(指やマウスで回せる)。over(pr) で曲線などをかき加える
class Surface extends Plot {
  constructor(box, o, f, over) {
    super(box, { axes: false, ratio: 1, x: [-1.6, 1.6], y: [-1.6, 1.6], sz: 0.42, zc: 2, inner: 0, ...o }, q => {
      const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pit), sp = Math.sin(this.pit), h = q.sz, C = [], r0 = q.inner;
      const pr = (x, y, z) => { const u = x * cy - y * sy, v = x * sy + y * cy; return [u, v * sp + h * z * cp, -v * cp + h * z * sp]; }, P = (r, t) => { const x = r * Math.cos(t), y = r * Math.sin(t); return pr(x, y, f(x, y)); };
      for (let i = 0; i < 12; i++) for (let j = 0; j < 48; j++) { const r = r0 + (1 - r0) * i / 12, s = r0 + (1 - r0) * (i + 1) / 12, t = j * Math.PI / 24, u = t + Math.PI / 24, k = [P(r, t), P(s, t), P(s, u), P(r, u)], m = (r + s) / 2, w = (t + u) / 2; C.push([k.reduce((a, b) => a + b[2], 0), k, f(m * Math.cos(w), m * Math.sin(w))]); }
      C.sort((a, b) => a[0] - b[0]);
      for (const [, k, z] of C) { const w = Math.max(-1, Math.min(1, z / q.zc)), c = w >= 0 ? `rgb(${Math.round(240 - 175 * w)},${Math.round(245 - 105 * w)},${Math.round(250 - 40 * w)})` : `rgb(${Math.round(250 + 5 * w)},${Math.round(245 + 110 * w)},${Math.round(235 + 175 * w)})`; q.path(k, { fill: c, c: "rgba(40,60,80,.35)", w: 0.6 }); }
      over(q, (x, y, z) => pr(x, y, z));
      const o = pr(0, 0, 0); for (const [s, x, y, z] of [["x", 1.35, 0, 0], ["y", 0, 1.35, 0], ["z", 0, 0, 0.48 / h]]) { const e = pr(x, y, z); q.arrow(o[0], o[1], e[0], e[1], { c: COL.sub, w: 1.3, head: 8 }); q.text(s, e[0], e[1], { dx: 5, dy: -6 }); }
    });
    this.yaw = -0.6; this.pit = 0.5; this.drag((dx, dy) => { this.yaw += dx * 0.01; this.pit = Math.max(0.05, Math.min(1.5, this.pit + dy * 0.01)); this.redraw(); }, true);
  }
}
// 空間の図(指やマウスで回せる)。scene(s) の中で poly・line・arrow3・dot3・text3 を呼ぶと,奥から順にかく
class Space extends Plot {
  constructor(box, o, scene) {
    super(box, { axes: false, ratio: 0.86, size: 2, len: 1, ...o }, q => {
      const k = q.size * 1.18, a = (q.R - q.L) / (q.B - q.T); q.xr = [-k * a, k * a]; q.yr = [-k, k]; const cy = Math.cos(q.yaw), sy = Math.sin(q.yaw), cp = Math.cos(q.pit), sp = Math.sin(q.pit);
      q.pr = ([x, y, z]) => { const u = x * cy - y * sy, v = x * sy + y * cy; return [u, v * sp + z * cp, -v * cp + z * sp]; }; q.it = []; q.top = [];
      if (q.len) ["x", "y", "z"].forEach((s, i) => { const e = [0, 0, 0], f = [0, 0, 0]; e[i] = q.size * 1.08 * q.len; f[i] = -q.size * 0.25 * q.len; q.arrow3(f, e, { c: COL.axis, w: 1.2, head: 8 }); q.text3(s, e, { dx: 6, dy: -5, c: COL.sub }); });
      scene(q); q.it.sort((a, b) => a[0] - b[0]); q.it.forEach(z => z[1]()); q.top.forEach(f => f());
    });
    this.yaw = o.yaw === undefined ? -0.6 : o.yaw; this.pit = o.pit === undefined ? 0.42 : o.pit; this.drag((dx, dy) => { this.yaw += dx * 0.01; this.pit = Math.max(-1.5, Math.min(1.5, this.pit + dy * 0.01)); this.redraw(); }, true);
  }
  put(d, f) { this.it.push([d, f]); }
  // 方向 n と見る向きのなす角の余弦が c に近くなるように,はじめの向きを選ぶ
  look(n, c, front) { let b = 9; for (const y of front ? [-2.2, -1.9, -2.5, -1.2, -0.6, 2.5, 2.2, 1.9, 0.6, 1.2] : [-0.6, -0.9, -0.3, -1.2, 0, -1.6, 0.4, 0.8, 1.2]) for (const p of [0.42, 0.3, 0.6]) { const e = dot([-Math.sin(y) * Math.cos(p), -Math.cos(y) * Math.cos(p), Math.sin(p)], n), d = Math.abs((front ? e : Math.abs(e)) / norm(n) - c); if (d < b - 0.05) { b = d; this.yaw = y; this.pit = p; } } }
  // 光のあたり方で明るさを変える。rgb は [r, g, b]
  poly(P, rgb, o = {}) {
    const Q = P.map(this.pr), d = Q.reduce((s, p) => s + p[2], 0) / Q.length, [a, b, c] = Q, u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = o.n ? this.pr(o.n) : [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1;
    const k = o.flat ? 1 : 0.5 + 0.5 * Math.abs((0.45 * n[0] + 0.55 * n[1] + 0.7 * n[2]) / l), col = `rgba(${rgb.map(z => Math.round(z * k)).join(",")},${o.al || 1})`; this.put(d + (o.up || 0), () => this.path(Q, { fill: col, c: o.edge || (o.al ? "none" : col), w: o.w || 0.7 }));
  }
  line(P, o = {}) { const Q = P.map(this.pr); for (let i = 0; i + 1 < Q.length; i++) this.put((Q[i][2] + Q[i + 1][2]) / 2 + (o.up || 0), () => this.path([Q[i], Q[i + 1]], o)); }
  seg(a, b, o = {}) { const n = 14, P = []; for (let i = 0; i <= n; i++) P.push(a.map((v, j) => v + (b[j] - v) * i / n)); if (!o.dash) return this.line(P, o); const Q = P.map(this.pr); this.put(Q[7][2] + (o.up || 0), () => this.path([Q[0], Q[n]], o)); }
  arrow3(a, b, o = {}) { const n = 10, m = a.map((v, j) => v + (b[j] - v) * 0.9); this.seg(a, m, { c: o.c || COL.a, w: o.w || 3, up: o.up }); const p = this.pr(a.map((v, j) => v + (b[j] - v) * 0.55)), q = this.pr(b); this.put(q[2] + (o.up || 0) + 0.01, () => this.arrow(p[0], p[1], q[0], q[1], { c: o.c, w: o.w || 3, head: o.head || 12 })); }
  dot3(p, o = {}) { const q = this.pr(p); this.put(q[2] + 0.05 + (o.up || 0), () => this.dot(q[0], q[1], o)); }
  text3(s, p, o) { const q = this.pr(p); this.top.push(() => this.text(s, q[0], q[1], o)); }
}
const dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0), add = (a, b, k = 1) => a.map((v, i) => v + k * b[i]), mul = (a, k) => a.map(v => v * k), norm = a => Math.sqrt(dot(a, a));
const vecText = (v, d) => "(" + v.map(z => d === undefined ? num(+z.toFixed(3)) : fmt(z, d)).join(", ") + ")";
const pair = fig => { const b = el("div", { class: "pair" }); fig.append(b); return b; };

function boot() {
  const main = document.querySelector("main"), nav = document.querySelector("nav"), secs = [];
  const show = i => { secs.forEach((s, j) => { s.hidden = i !== j; }); [...nav.children].forEach((b, j) => b.setAttribute("aria-current", i === j ? "true" : "false")); };
  SIMS.forEach((s, i) => {
    const box = el("section", {}, el("h2", {}, s.title), el("p", { class: "lead", html: s.lead }));
    const body = el("div", { class: "body" }), fig = el("div", { class: "fig" }), side = el("div", { class: "side" });
    body.append(fig, side); box.append(body); main.append(box); secs.push(box); s.make(fig, side);
    if (!(window.PRESET && s.free)) {
    const q = el("div", { class: "qs" }, el("h3", {}, "考えてみよう"));
    s.qs.forEach(([a, b]) => q.append(el("details", {}, el("summary", { html: a }), el("p", { html: b })))); box.append(q); }
    nav.append(el("button", { type: "button", onclick: () => show(i) }, s.short));
  });
  nav.hidden = SIMS.length < 2; show(0);
}
