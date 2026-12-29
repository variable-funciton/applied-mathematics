SIMS.push({
  short: "2つの球面", title: "2つの球面の交わり",
  lead: "2つの球面の交わりを，回しながら見る．半径 <i>r</i> を変えると，離れている・接する・交わる，と変わる．交わってできる図形は円で，その中心は直線 AB の上にある．",
  make(fig, side) {
    const p = Object.assign({ A: [-1, 0, 1], B: [1, 2, 0], r1: 3, r: 2 }, window.PRESET), d = norm(add(p.B, p.A, -1)), e = mul(add(p.B, p.A, -1), 1 / d); let plane = true, tri = false, val = false;
    const lo = Math.max(0, d - p.r1), top = Math.ceil(p.r1 + d + 1), C = mul(add(p.A, p.B), 0.5), k = 2 / (Math.max(p.r1, p.r) + d / 2), S = q => mul(add(q, C, -1), k);
    const w0 = Math.abs(e[2]) < 0.8 ? [0, 0, 1] : [1, 0, 0], x3 = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], u0 = x3(e, w0), u = mul(u0, 1 / norm(u0)), v = x3(e, u);
    const G = () => { const s = (d * d + p.r1 ** 2 - p.r ** 2) / (2 * d), q = p.r1 ** 2 - s * s; return { s, q, H: add(p.A, e, s), rho: q > 0 ? Math.sqrt(q) : 0 }; };
    const at = (g, t) => add(add(g.H, u, g.rho * Math.cos(t)), v, g.rho * Math.sin(t));
    const sp = new Space(fig, { size: 2.2, ratio: 0.8, len: 0, label: "2つの球面" }, q => {
      const ball = (c, r, col, al) => { const P = (i, j) => { const a = Math.PI * i / 12, b = Math.PI * j / 12; return S(add(c, [r * Math.sin(a) * Math.cos(b), r * Math.sin(a) * Math.sin(b), r * Math.cos(a)])); }; for (let i = 0; i < 12; i++) for (let j = 0; j < 24; j++) { const Q = i === 0 ? [P(1, j), P(1, j + 1), P(0, j)] : [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; q.poly(Q, col, { al, edge: `rgba(${col.join(",")},.35)`, w: 0.5 }); } };
      const g = G(), O = S([0, 0, 0]); ball(p.A, p.r1, [70, 140, 220], 0.2); ball(p.B, p.r, [235, 150, 70], 0.2);
      if (norm(O) < 3) ["x", "y", "z"].forEach((n, i) => { const f = [0, 0, 0]; f[i] = 1.1 / k; const E = S(f); q.arrow3(O, E, { c: COL.axis, w: 1.2, head: 8 }); q.text3(n, E, { dx: 5, dy: -5, c: COL.sub }); });
      if (g.q > 1e-9) { const c = []; for (let i = 0; i <= 60; i++) c.push(S(at(g, Math.PI * i / 30))); q.line(c, { c: COL.b, w: 3.5, up: 0.06 }); if (plane) { const m = Math.max(g.rho * 1.35, 0.5 / k); q.poly([[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([a, b]) => S(add(add(g.H, u, a * m), v, b * m))), [235, 120, 90], { al: 0.2, flat: true, edge: "rgba(194,65,12,.6)" }); } if (tri) { const P = S(at(g, 0.6)); q.seg(S(p.A), P, { c: COL.a, w: 3, up: 0.1 }); q.seg(S(g.H), P, { c: COL.b, w: 3, up: 0.1 }); q.dot3(P, { c: COL.ink, r: 4 }); q.text3("P", P, { dx: 8, dy: -8 }); } q.dot3(S(g.H), { c: COL.b, r: 4 }); q.text3("H", S(g.H), { c: COL.b, dx: 7, dy: 12 }); q.seg(S(p.A), S(g.H), { c: COL.sub, w: 1.6, up: 0.1 }); }
      q.seg(S(p.A), S(p.B), { c: COL.ink, w: 1.8, up: 0.1 }); q.dot3(S(p.A), { c: COL.a }); q.dot3(S(p.B), { c: "#d97706" }); q.text3("A", S(p.A), { dx: -16, dy: -8, c: COL.a }); q.text3("B", S(p.B), { dx: 8, dy: -8, c: "#b45309" });
    });
    sp.look(e, 0.3); const M = Math.max(p.r1, d + p.r), pl = new Plot(fig, { x: [-p.r1 * 1.1, Math.max(p.r1, d + p.r) * 1.1], y: [-Math.max(p.r1, p.r) * 1.1, Math.max(p.r1, p.r) * 1.1], ratio: 0.5, equal: true, axes: false, label: "切り口" }, q => {
      const c = (x, r) => { const L = []; for (let i = 0; i <= 90; i++) L.push([x + r * Math.cos(Math.PI * i / 45), r * Math.sin(Math.PI * i / 45)]); return L; }, g = G(); q.path(c(0, p.r1), { c: COL.a }); q.path(c(d, p.r), { c: "#d97706" }); q.path([[-9 * M, 0], [9 * M, 0]], { c: COL.grid, w: 1.5 });
      if (g.q > 1e-9) { q.path([[g.s, -g.rho], [g.s, g.rho]], { c: COL.b, w: 3 }); q.path([[0, 0], [g.s, g.rho]], { c: COL.a, w: 1.5, dash: [5, 4] }); q.dot(g.s, 0, { c: COL.b, r: 4 }); q.text("H", g.s, 0, { c: COL.b, dx: 6, dy: 12 }); } q.dot(0, 0, { c: COL.a, r: 4 }); q.dot(d, 0, { c: "#d97706", r: 4 }); q.text("A", 0, 0, { dx: -4, dy: 14, c: COL.a, al: "center" }); q.text("B", d, 0, { dx: 4, dy: 14, c: "#b45309", al: "center" });
    });
    fig.append(el("div", { class: "key" }, "上の図は，指やマウスで回せる．赤い円が交わり．下の図は，直線 AB をふくむ平面で切ったもの．")); const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const g = G(), z = 0.006, a = Math.abs(p.r - p.r1), s = p.r + p.r1, t = d > s + z ? "離れている(共有点はない)" : a > d + z ? "一方が他方の内側にある(共有点はない)" : Math.abs(d - s) <= z ? "外側で接する(共有点は1つ)" : Math.abs(a - d) <= z ? "内側で接する(共有点は1つ)" : "交わる(共有点は円になる)";
      let h = `<div class="m">A${vecText(p.A)}，半径 ${num(p.r1)}；B${vecText(p.B)}，<i>r</i> = ${fmt(p.r)}</div><div><b>${t}</b></div>`;
      if (val) h += `<div>AB = ${fmt(d, 3)}，半径の差 = ${fmt(a, 3)}，半径の和 = ${fmt(s, 3)}</div>` + (g.q > 1e-9 ? `<div>円の中心 H${vecText(g.H, 3)}，円の半径 = <b>${fmt(g.rho, 3)}</b></div><div>AH² + HP² = ${fmt(g.s * g.s, 3)} + ${fmt(g.q, 3)} = ${fmt(p.r1 ** 2, 3)}</div>` : ""); res.innerHTML = h; sp.redraw(); pl.redraw();
    };
    const R = slider(side, "<i>S</i>₂ の半径 <i>r</i>", 0.05, top, 0.01, p.r, z => { p.r = z; upd(); }), b = el("div", { class: "btns" }); side.append(b); let z = 1; player(b, t => { p.r += z * t * top / 7; if (p.r > top) { p.r = top; z = -1; } if (p.r < 0.05) { p.r = 0.05; z = 1; } R.set(p.r); upd(); }); button(b, "はじめの半径にもどす", () => { p.r = r0; R.set(r0); upd(); });
    const r0 = p.r; check(side, "円をふくむ平面を表示", plane, c => { plane = c; upd(); }); check(side, "直角三角形 AHP を表示", tri, c => { tri = c; upd(); }); check(side, "値を表示(答えも出る)", val, c => { val = c; upd(); }); side.append(res); upd();
  },
  qs: [["<i>r</i> を動かして，2つの球面が接するときを探せ．そのとき，AB と2つの半径の間に，どんな関係があるか．", "外側で接するときは AB = (半径の和)，内側で接するときは AB = (半径の差) となる．交わるのは，AB がこの2つの値の間にあるときである．"],
  ["円の中心 H は，いつも線分 AB の上にあるか．", "直線 AB の上にはあるが，線分の外に出ることもある．一方の球面が他方にくらべて小さいときや，半径の差が大きいときに確かめよ．"],
  ["円の半径は，どの直角三角形から求められるか．", "A，H と，円の上の点 P でできる直角三角形 AHP で，AP は球面の半径である．三平方の定理から HP² = AP² − AH² となる．"]]
});
