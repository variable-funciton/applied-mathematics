SIMS.push({
  short: "2次曲面", title: "2次曲面の分類",
  lead: "<span class='m'><i>ax</i>² + <i>by</i>² + <i>cz</i>² + <i>dxy</i> = <i>k</i></span> の曲面を回して見る．曲面の種類は，対称行列の固有値の符号と <i>k</i> で決まる．曲面は，見やすい範囲だけをかいている．",
  make(fig, side) {
    const p = { a: 1, b: 1, c: -1, d: 0, k: 1, h: 0.6 }, W = 2; let T = []; const f = (x, y, z) => p.a * x * x + p.b * y * y + p.c * z * z + p.d * x * y - p.k;
    // 立方体を四面体に分けて,f = 0 の面を三角形で求める
    const build = () => {
      T = []; const n = 24, s = 2 * W / n, g = i => -W + i * s, F = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) for (let k = 0; k <= n; k++) F.push(f(g(i), g(j), g(k)) || 1e-9); const at = (i, j, k) => F[(i * (n + 1) + j) * (n + 1) + k], C = [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], H = [[0, 5, 1, 6], [0, 1, 2, 6], [0, 2, 3, 6], [0, 3, 7, 6], [0, 7, 4, 6], [0, 4, 5, 6]];
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (let k = 0; k < n; k++) {
        const V = C.map(c => at(i + c[0], j + c[1], k + c[2])); let m = 0; V.forEach(v => { if (v > 0) m++; }); if (m === 0 || m === 8) continue;
        const X = C.map(c => [g(i + c[0]), g(j + c[1]), g(k + c[2])]);
        for (const h of H) { const A = h.filter(q => V[q] > 0), B = h.filter(q => V[q] <= 0), c = (a, b) => { const t = V[a] / (V[a] - V[b]); return X[a].map((v, e) => v + t * (X[b][e] - v)); }; if (A.length === 1) T.push(B.map(b => c(A[0], b))); else if (B.length === 1) T.push(A.map(a => c(a, B[0]))); else if (A.length === 2) T.push([c(A[0], B[0]), c(A[0], B[1]), c(A[1], B[1]), c(A[1], B[0])]); }
      }
    };
    const sp = new Space(fig, { size: 2.35, ratio: 0.72, label: "2次曲面" }, s => {
      T.forEach(t => { const [x, y, z] = t[0]; s.poly(t, [120, 182, 245], { n: [2 * p.a * x + p.d * y, 2 * p.b * y + p.d * x, 2 * p.c * z] }); }); const q = [[-W, -W], [W, -W], [W, W], [-W, W]].map(([x, y]) => [x, y, p.h]); s.line([...q, q[0]], { c: COL.b, w: 1.2 }); cut(p.h).forEach(e => s.line(e.map(([x, y]) => [x, y, p.h]), { c: COL.b, w: 3.5, up: 0.08 }));
    });
    const cut = h => { const N = 60, s = 2 * W / N, R = []; for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const c = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([a, b]) => [-W + a * s, -W + b * s]), v = c.map(([x, y]) => f(x, y, h) || 1e-9), P = []; for (let k = 0; k < 4; k++) { const l = (k + 1) % 4; if (v[k] > 0 !== v[l] > 0) { const t = v[k] / (v[k] - v[l]); P.push([c[k][0] + t * (c[l][0] - c[k][0]), c[k][1] + t * (c[l][1] - c[k][1])]); } } for (let k = 0; k + 1 < P.length; k += 2) R.push([P[k], P[k + 1]]); } return R; };
    const pl = new Plot(fig, { x: [-W, W], y: [-W, W], ratio: 0.42, equal: true, label: "切り口" }, g => g.clip(() => cut(p.h).forEach(e => g.path(e, { c: COL.b, w: 3 }))));
    fig.append(el("div", { class: "key" }, "赤い線：z = h で切った切り口．下の図は，切り口を真上から見たもの．")); const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = (b = true) => {
      if (b) build(); const e = eig2(p.a, p.d / 2, p.d / 2, p.b), L = [...e.re, p.c].map(v => Math.abs(v) < 1e-9 ? 0 : v), M = p.k < 0 ? L.map(v => -v) : L, u = M.filter(v => v > 0).length, w = M.filter(v => v < 0).length; let n;
      if (p.k === 0) n = u + w === 0 ? "空間全体(左辺がいつも 0)" : u && w ? (u + w === 3 ? "円すい面(楕円すい面)" : "交わる2平面") : u + w === 3 ? "原点だけ" : u + w === 2 ? "直線" : "1つの平面";
      else n = u === 0 ? "曲面はない" : u === 3 ? (Math.max(...M) - Math.min(...M) < 1e-9 ? "球面" : "楕円面") : u === 2 ? (w ? "一葉双曲面" : "楕円柱面(円柱面)") : w === 2 ? "二葉双曲面" : w === 1 ? "双曲柱面" : "平行な2平面";
      const I = p.k ? `<div><i>k</i> の符号に合わせた固有値：正が ${u} 個，負が ${w} 個，0 が ${3 - u - w} 個</div>` : "";
      res.innerHTML = `<div class="m">${terms([[p.a, "<i>x</i>²"], [p.b, "<i>y</i>²"], [p.c, "<i>z</i>²"], [p.d, "<i>xy</i>"]])} = ${num(p.k)}</div><div>固有値：<b>${[...L].sort((a, b) => b - a).map(v => fmt(v)).join("，")}</b></div>${I}<div>曲面の種類：<b>${n}</b></div>`; sp.redraw(); pl.redraw();
    };
    const Q = [["一葉双曲面", 1, 1, -1, 0, 1], ["二葉双曲面", 1, -1, -1, 0, 1], ["楕円面", 1, 0.5, 1.5, 0, 1], ["楕円柱面", 1, 0.5, 0, 0, 1], ["双曲柱面", 1, -1, 0, 0, 1], ["円すい面", 1, 1, -1, 0, 0], ["xy の項をふくむ例", 1, 1, 0, 1.5, 1]], S = {};
    choice(side, "例を選ぶ", Q.map(q => q[0]), i => { ["a", "b", "c", "d", "k"].forEach((k, j) => { p[k] = Q[i][j + 1]; S[k].set(p[k]); }); upd(); });
    [["a", "<i>x</i>² の係数"], ["b", "<i>y</i>² の係数"], ["c", "<i>z</i>² の係数"], ["d", "<i>xy</i> の係数"]].forEach(([k, l]) => { S[k] = slider(side, l, k === "d" ? -4 : -2, k === "d" ? 4 : 2, 0.5, p[k], v => { p[k] = v; upd(); }); }); S.k = slider(side, "右辺 <i>k</i>", -1, 1, 1, 1, v => { p.k = v; upd(); });
    const H = slider(side, "切る高さ <i>h</i>", -2, 2, 0.05, p.h, v => { p.h = v; upd(false); }), b = el("div", { class: "btns" }); side.append(b); let z = 1; player(b, d => { p.h += z * d * 0.8; if (Math.abs(p.h) > 2) { p.h = Math.sign(p.h) * 2; z = -Math.sign(p.h); } H.set(p.h); upd(false); }); side.append(res); upd();
  },
  qs: [["一葉双曲面と二葉双曲面は，<i>z</i> = <i>h</i> で切った切り口にどのようなちがいがあるか．(例の2つをくらべよ．)", "例の一葉双曲面 <i>x</i>² + <i>y</i>² − <i>z</i>² = 1 は，どの高さで切っても円が現れ，つながっている．二葉双曲面 <i>x</i>² − <i>y</i>² − <i>z</i>² = 1 は <i>x</i> 軸の向きに2つに分かれ，切り口は双曲線になる．"],
  ["右辺を 1 から −1 に変えると，一葉双曲面は何に変わるか．", "二葉双曲面に変わる．両辺に −1 をかけると右辺は 1 になり，固有値の符号がすべて反対になるので，正が1個，負が2個になる．答案では，右辺を正にそろえてから符号を数える．"],
  ["「<i>xy</i> の項をふくむ例」で，<i>xy</i> の係数を 2 より大きくすると，何に変わるか．", "固有値は 1 ± <i>d</i>/2 と 0 なので，<i>d</i> &gt; 2 では正・負・0 が1個ずつになり，双曲柱面になる．係数の符号だけを見てもわからない．"]]
});
