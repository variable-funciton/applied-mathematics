SIMS.push({
  short: "曲面と等高線", title: "2変数関数の曲面と等高線", free: true,
  lead: "曲面 <span class='m'><i>z</i> = <i>f</i>(<i>x</i>, <i>y</i>)</span> を回して見る．水平な平面 <i>z</i> = <i>h</i> で切った切り口を，真上から見たものが等高線である．<i>h</i> を動かして，極大・極小・最大・最小の点で等高線がどうなるかを見る．",
  make(fig, side) {
    // D:n × n のますの格子の点 x, y, z(長方形・円板・三角形)。edge:範囲のふち,curve:条件の曲線,p:しるしの点,h:等高線の高さ
    const EX = [
      ["極小(お椀の形)", (x, y) => x * x + x * y + y * y, 1.5, [[0, 0, "極小"]]],
      ["極値でない点(峠の形)", (x, y) => x * x - y * y, 1.5, [[0, 0, "極値でない"]]],
      ["山と峠", (x, y) => 3 * x * y - x ** 3 - y ** 3, 1.8, [[0, 0, "極値でない"], [1, 1, "極大"]]],
      ["円の上での最大・最小", (x, y) => x + y + 3, 1.6, [[Math.SQRT1_2, Math.SQRT1_2, "最大"], [-Math.SQRT1_2, -Math.SQRT1_2, "最小"]], true]
    ];
    const grid = ([, f, w, p, c]) => { const n = 36, D = { n, x: [], y: [], z: [], box: [-w, w, -w, w], equal: true, edge: [], curve: [], p: p.map(([a, b, s]) => [a, b, f(a, b), s]), h: [] }; for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) { const x = -w + 2 * w * i / n, y = -w + 2 * w * j / n; D.x.push(x); D.y.push(y); D.z.push(f(x, y)); } if (c) for (let i = 0; i <= 72; i++) { const a = Math.cos(Math.PI * i / 36), b = Math.sin(Math.PI * i / 36); D.curve.push([a, b, f(a, b)]); } const s = [...D.z].sort((a, b) => a - b); D.h = [0.04, 0.17, 0.31, 0.46, 0.62, 0.78, 0.93].map(q => s[Math.floor(q * (s.length - 1))]).concat(D.p.filter(q => q[3] !== "極大" && q[3] !== "極小").map(q => q[2])); return D; };
    let D, lo, hi, h, S, H, plane = true, on = true, Z = {};
    const iso = v => {
      if (Z[v]) return Z[v]; const R = [], m = D.n + 1, e = v + 1e-7 * (hi - lo);
      for (let i = 0; i < D.n; i++) for (let j = 0; j < D.n; j++) { const c = [i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], s = []; for (let k = 0; k < 4; k++) { const a = c[k], b = c[(k + 1) % 4], A = D.z[a] - e, B = D.z[b] - e; if (A > 0 !== B > 0) { const t = A / (A - B); s.push([D.x[a] + t * (D.x[b] - D.x[a]), D.y[a] + t * (D.y[b] - D.y[a])]); } } for (let k = 0; k + 1 < s.length; k += 2) R.push([s[k], s[k + 1]]); }
      if (Object.keys(Z).length > 60) Z = {}; return Z[v] = R;
    };
    const load = d => {
      D = d; Z = {}; lo = Math.min(...D.z); hi = Math.max(...D.z); const [a, b, c, e] = D.box, kx = 3 / (b - a), ky = 3 / (e - c), k = Math.min(kx, ky), kz = 2.2 / Math.max(hi - lo, 1e-9);
      S = (x, y, z) => [(x - (a + b) / 2) * (D.equal ? k : kx), (y - (c + e) / 2) * (D.equal ? k : ky), (z - (lo + hi) / 2) * kz];
    };
    const PRE = window.PRESET; load(PRE || grid(EX[0])); h = lo + 0.5 * (hi - lo);
    const sp = new Space(fig, { size: 2.05, ratio: 0.8, len: 0, pit: 0.55, label: "曲面" }, s => {
      const m = D.n + 1, F = i => S(D.x[i], D.y[i], D.z[i]), [a, b, c, e] = D.box, z0 = lo - 0.12 * (hi - lo);
      for (let i = 0; i < D.n; i++) for (let j = 0; j < D.n; j++) { const k = [i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], w = (k.reduce((q, t) => q + D.z[t], 0) / 4 - lo) / (hi - lo || 1), g = w < 0.5 ? [110 + 270 * w, 165 + 140 * w, 235] : [245, 235 - 110 * (2 * w - 1), 235 - 145 * (2 * w - 1)]; s.poly(k.map(F), g); }
      for (let i = 0; i <= D.n; i += 4) { const u = [], v = []; for (let j = 0; j <= D.n; j++) { u.push(F(i * m + j)); v.push(F(j * m + i)); } s.line(u, { c: "rgba(30,45,65,.4)", w: 0.8, up: 0.03 }); s.line(v, { c: "rgba(30,45,65,.4)", w: 0.8, up: 0.03 }); }
      const B = [[a, c], [b, c], [b, e], [a, e], [a, c]].map(([x, y]) => S(x, y, z0)); s.line(B, { c: COL.axis, w: 1.2 }); s.text3("x", S((a + b) / 2, c, z0), { dy: 12, c: COL.sub }); s.text3("y", S(b, (c + e) / 2, z0), { dx: 8, dy: 6, c: COL.sub });
      if (on) D.h.forEach(v => iso(v).forEach(q => s.line(q.map(([x, y]) => S(x, y, v)), { c: "#475569", w: 1.3, up: 0.05 })));
      for (const q of [...D.edge, D.curve]) if (q.length) s.line(q.map(t => S(...t)), { c: COL.ink, w: 3.2, up: 0.08 });
      iso(h).forEach(q => s.line(q.map(([x, y]) => S(x, y, h)), { c: COL.b, w: 3.2, up: 0.1 })); if (plane) s.poly([[a, c], [b, c], [b, e], [a, e]].map(([x, y]) => S(x, y, h)), [235, 120, 90], { al: 0.16, flat: true, edge: "rgba(194,65,12,.7)" });
      D.p.forEach(([x, y, z, t]) => { s.dot3(S(x, y, z), { c: COL.c, up: 0.15 }); if (t) s.text3(t, S(x, y, z), { dx: 8, dy: -11, font: "bold 13px sans-serif" }); });
    });
    const view = { x: [0, 1], y: [0, 1], ratio: 0.72, equal: true, label: "等高線" }, pl = new Plot(fig, view, g => g.clip(() => {
      D.h.forEach(v => iso(v).forEach(q => g.path(q, { c: "#94a3b8", w: 1.5 }))); iso(h).forEach(q => g.path(q, { c: COL.b, w: 3 }));
      for (const q of [...D.edge, D.curve]) if (q.length) g.path(q, { c: COL.ink, w: 2.6 }); D.p.forEach(([x, y, , t]) => { g.dot(x, y, { c: COL.c }); if (t) { const r = g.X(x) > g.w * 0.72; g.text(t, x, y, { dx: r ? -8 : 8, dy: g.Y(y) < 36 ? 12 : -12, al: r ? "right" : "left", font: "bold 13px sans-serif" }); } });
    }));
    const fit = () => { const [a, b, c, e] = D.box, u = (b - a) * 0.04, v = (e - c) * 0.04; pl.x = [a - u, b + u]; pl.y = [c - v, e + v]; pl.equal = !!D.equal; };
    fig.append(el("div", { class: "key" }, "上の図は，指やマウスで回せる．赤い線：高さ h の切り口．下の図は，等高線を真上から見たもの．高さは，曲面のいちばん低いところを 0%，高いところを 100% として動かす．")); const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => { res.innerHTML = `<div class="m"><i>h</i> = ${fmt(h)}</div>` + D.p.filter(q => q[3]).map(([x, y, z, t]) => `<div>${t}：点 (${fmt(x)}, ${fmt(y)}) で <i>z</i> = ${fmt(z)}</div>`).join(""); sp.redraw(); pl.redraw(); };
    fit(); if (!PRE) choice(side, "例を選ぶ", EX.map(q => q[0]), i => { load(grid(EX[i])); fit(); h = lo + 0.5 * (hi - lo); H.set(50); upd(); });
    H = slider(side, "高さ <i>h</i>(%)", 0, 100, 0.5, 50, v => { h = lo + v / 100 * (hi - lo); upd(); });
    const b = el("div", { class: "btns" }); side.append(b); let t = 50, d = 1; player(b, s => { t = (h - lo) / (hi - lo) * 100 + d * s * 14; if (t > 99) { t = 99; d = -1; } if (t < 1) { t = 1; d = 1; } h = lo + t / 100 * (hi - lo); H.set(t); upd(); });
    [...new Map(D.p.filter(q => PRE && q[3]).map(q => [q[2].toFixed(4), q])).values()].forEach(q => button(b, `「${q[3]}」の点の高さ`, () => { h = q[2]; H.set((h - lo) / (hi - lo) * 100); upd(); }));
    check(side, "切る平面を表示", plane, v => { plane = v; upd(); }); check(side, "曲面の上に等高線をかく", on, v => { on = v; upd(); }); side.append(res); upd();
  },
  qs: [["「極小(お椀の形)」で <i>h</i> を小さくしていくと，切り口はどう変わるか．", "輪がだんだん小さくなり，極小の点で1点になって消える．極大の点では，<i>h</i> を大きくしていくと同じように消える．"],
  ["「極値でない点(峠の形)」で <i>h</i> を 0 の前後で動かすと，切り口はどう変わるか．", "<i>h</i> = 0 のとき2つの直線が交わり，その前後では曲線のつながり方が入れかわる．点のすぐ近くに，高いところと低いところの両方があるので，極値ではない．"],
  ["「円の上での最大・最小」で，黒い円の上で最大になる点では，等高線と円はどのような位置関係か．", "接している．等高線が円と2点で交わっているうちは，円の上にもっと高い点がある．ラグランジュの未定乗数法は，この「接する」という条件を式にしたものである．"]]
});
