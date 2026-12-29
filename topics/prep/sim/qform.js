// 対称行列の固有値と固有ベクトル(ヤコビ法)。固有値の小さい順に [値, 向き] を返す
function jacobi3(M) {
  const A = M.map(r => [...r]), V = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  for (let n = 0; n < 60; n++) for (const [p, q] of [[0, 1], [0, 2], [1, 2]]) {
    if (Math.abs(A[p][q]) < 1e-14) continue; const t = 0.5 * Math.atan2(2 * A[p][q], A[q][q] - A[p][p]), c = Math.cos(t), s = Math.sin(t);
    for (let k = 0; k < 3; k++) { const a = A[k][p], b = A[k][q]; A[k][p] = c * a - s * b; A[k][q] = s * a + c * b; }
    for (let k = 0; k < 3; k++) { const a = A[p][k], b = A[q][k]; A[p][k] = c * a - s * b; A[q][k] = s * a + c * b; }
    for (let k = 0; k < 3; k++) { const a = V[k][p], b = V[k][q]; V[k][p] = c * a - s * b; V[k][q] = s * a + c * b; }
  }
  return [0, 1, 2].map(i => [Math.abs(A[i][i]) < 1e-9 ? 0 : A[i][i], V.map(r => r[i])]).sort((a, b) => a[0] - b[0]);
}
SIMS.push({
  free: true,
  short: "2次形式", title: "3変数の2次形式を図で見る",
  lead: "<span class='m'><i>x</i>，<i>y</i>，<i>z</i></span> の2次形式 <i>f</i> について，曲面 <i>f</i> = 1 の形や，球面の上での <i>f</i> の大きさを，回しながら見る．",
  make(fig, side) {
    const I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], Q = [
      { n: "文字 a を変える：f = 1 の形", t: "ell", A0: [[2, 0, 0], [0, 2, 0], [0, 0, 2]], A1: [[0, 1, 1], [1, 0, 1], [1, 1, 0]], lo: -1, hi: 2 },
      { n: "楕円面の3つの半軸", t: "axes", A: [[2, 1, 0], [1, 2, 0], [0, 0, 4]] },
      { n: "球面の上での最大・最小", t: "max", A: [[2, 0, 1], [0, 1, 0], [1, 0, 2]] }];
    let V = null, a = 0.5, val = false, axes = true, T = [], E = [], W = 1, A = I, th = 60, ph = 30; const lst = window.PRESET ? [window.PRESET] : Q;
    const f = v => A.reduce((s, r, i) => s + v[i] * dot(r, v), 0), S = v => mul(v, 2 / W), at = () => { const x = th * Math.PI / 180, y = ph * Math.PI / 180; return [Math.sin(x) * Math.cos(y), Math.sin(x) * Math.sin(y), Math.cos(x)]; };
    // 立方体を四面体に分けて,f = 1 の面を求める
    const build = () => {
      A = V.t === "ell" ? V.A0.map((r, i) => r.map((v, j) => v + a * V.A1[i][j])) : V.A; E = jacobi3(A); T = [];
      W = V.t === "max" ? 1.35 : V.t === "axes" ? 1.1 / Math.sqrt(E[0][0]) : 2 / Math.sqrt(Math.min(...V.A0.map((r, i) => r[i]))); if (V.t === "max") return;
      const n = 26, s = 2 * W / n, g = i => -W + i * s, F = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) for (let k = 0; k <= n; k++) F.push((f([g(i), g(j), g(k)]) - 1) || 1e-9); const v0 = (i, j, k) => F[(i * (n + 1) + j) * (n + 1) + k], C = [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], H = [[0, 5, 1, 6], [0, 1, 2, 6], [0, 2, 3, 6], [0, 3, 7, 6], [0, 7, 4, 6], [0, 4, 5, 6]];
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (let k = 0; k < n; k++) {
        const U = C.map(c => v0(i + c[0], j + c[1], k + c[2])), m = U.filter(v => v > 0).length; if (m === 0 || m === 8) continue;
        const X = C.map(c => [g(i + c[0]), g(j + c[1]), g(k + c[2])]);
        for (const h of H) { const P = h.filter(q => U[q] > 0), N = h.filter(q => U[q] <= 0), c = (p, q) => { const t = U[p] / (U[p] - U[q]); return X[p].map((v, e) => v + t * (X[q][e] - v)); }; if (P.length === 1) T.push(N.map(b => c(P[0], b))); else if (N.length === 1) T.push(P.map(p => c(p, N[0]))); else if (P.length === 2) T.push([c(P[0], N[0]), c(P[0], N[1]), c(P[1], N[1]), c(P[1], N[0])]); }
      }
    };
    const CA = ["#1463b8", "#2f7d4f", "#c2410c"], sp = new Space(fig, { size: 2.45, ratio: 0.8, label: "2次形式" }, q => {
      if (V.t === "max") {
        const lo = E[0][0], hi = E[2][0], P = (i, j) => { const x = Math.PI * i / 20, y = Math.PI * j / 20; return [Math.sin(x) * Math.cos(y), Math.sin(x) * Math.sin(y), Math.cos(x)]; }, c = u => u > 0.5 ? [245, 245 - 290 * (u - 0.5), 235 - 390 * (u - 0.5)] : [245 - 390 * (0.5 - u), 245 - 200 * (0.5 - u), 240];
        for (let i = 0; i < 20; i++) for (let j = 0; j < 40; j++) { const K = i === 0 ? [P(1, j), P(1, j + 1), P(0, 0)] : i === 19 ? [P(19, j), P(19, j + 1), P(20, 0)] : [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], m = P(i + 0.5, j + 0.5); q.poly(K.map(S), c((f(m) - lo) / (hi - lo)), { n: m }); }
        const m = at(); q.dot3(S(mul(m, 1.02)), { c: COL.ink, r: 6 }); if (val) [[2, "最大"], [0, "最小"]].forEach(([i, s]) => { if (Math.abs(E[i][0] - E[1][0]) < 1e-9) return; [1, -1].forEach(k => { const e = mul(E[i][1], k); q.seg(S(e), S(mul(e, 1.3)), { c: CA[i], w: 3, up: 0.05 }); q.text3(s, S(mul(e, 1.38)), { c: CA[i], font: "13px sans-serif", al: "center" }); }); });
      } else {
        T.forEach(t => q.poly(t.map(S), [120, 182, 245], { n: mul(A.map(r => dot(r, t[0])), 1) }));
        if (axes) E.forEach(([l, u], i) => { if (l <= 1e-9) return; const r = 1 / Math.sqrt(l); if (r > W * 1.6) return; [1, -1].forEach(k => q.seg(S(mul(u, k * r * 0.98)), S(mul(u, k * r + k * W * 0.16)), { c: CA[i], w: 4, up: 0.06 })); });
      }
    });
    const key = el("div", { class: "key" }), res = el("div", { class: "res", "aria-live": "polite" }); fig.append(key);
    const kind = () => { const p = E.filter(e => e[0] > 1e-6).length, m = E.filter(e => e[0] < -1e-6).length; return p === 3 ? (E[2][0] - E[0][0] < 1e-6 ? "球面" : "楕円面") : p === 0 ? "曲面はない" : m === 0 ? (p === 2 ? "楕円柱面(円柱面)" : "平行な2平面") : p === 2 ? "一葉双曲面" : m === 2 ? "二葉双曲面" : "双曲柱面"; };
    const upd = (b = true) => {
      if (b) build(); let h = `<div class="m"><i>f</i> = ${terms([[A[0][0], "<i>x</i>²"], [A[1][1], "<i>y</i>²"], [A[2][2], "<i>z</i>²"], [2 * A[0][1], "<i>xy</i>"], [2 * A[1][2], "<i>yz</i>"], [2 * A[0][2], "<i>zx</i>"]])}</div>`;
      if (V.t === "max") h += `<div>点 ${vecText(at(), 2)} での値：<b><i>f</i> = ${fmt(f(at()), 3)}</b></div>`; else if (V.t === "ell") h += `<div><i>f</i> = 1 が表す図形：<b>${kind()}</b></div>`;
      if (val) { h += `<div>固有値：<b>${E.map(e => fmt(e[0], 3)).join("，")}</b></div>`; if (V.t === "max") h += `<div>最大値 ${fmt(E[2][0], 3)}，最小値 ${fmt(E[0][0], 3)}</div>`; if (V.t === "axes") h += `<div>半軸の長さ：${E.map(e => fmt(1 / Math.sqrt(e[0]), 3)).join("，")}</div><div>体積：${fmt(4 / 3 * Math.PI / Math.sqrt(E.reduce((s, e) => s * e[0], 1)), 3)}</div>`; }
      res.innerHTML = h; sp.redraw();
    };
    if (lst.length > 1) choice(side, "見る場面", lst.map(q => q.n), i => set(lst[i]));
    const box = el("div"), set = v => {
      V = v; box.innerHTML = ""; key.textContent = V.t === "max" ? "指やマウスで回せる．赤いところほど f の値が大きく，青いところほど小さい．黒い点は，下の2つのつまみで動かせる．" : V.t === "axes" ? "指やマウスで回せる．色のついた線は，楕円面の3つの半軸の向き．" : "指やマウスで回せる．曲面は，見やすい範囲だけをかいている．";
      if (V.t === "ell") {
        const d = V.hi - V.lo, st = d < 1 ? 0.01 : d < 4 ? 0.02 : 0.05, r = v => Math.round(v / st) * st, lo = r(V.lo - d * 0.45), hi = r(V.hi + d * 0.45); a = r(V.lo + 0.8 * d); const s = slider(box, "<i>a</i> の値", lo, hi, st, a, v => { a = v; upd(); }), b = el("div", { class: "btns" }); box.append(b); let z = 1; player(b, t => { a += z * t * (hi - lo) / 9; if (a > hi) { a = hi; z = -1; } if (a < lo) { a = lo; z = 1; } s.set(a); upd(); });
      }
      if (V.t === "max") { slider(box, "<i>z</i> 軸からの角(度)", 0, 180, 1, th, v => { th = v; upd(false); }); slider(box, "まわる角(度)", 0, 360, 1, ph, v => { ph = v; upd(false); }); }
      else check(box, "軸(固有ベクトルの向き)を表示", axes, v => { axes = v; upd(false); });
      check(box, "値を表示(答えも出る)", val, v => { val = v; upd(false); }); upd();
    };
    side.append(box, res); set(lst[0]);
  },
  qs: [["「文字 <i>a</i> を変える」で，楕円面でなくなるのは，固有値がどうなったときか．", "いちばん小さい固有値が 0 になったとき，曲面はどこまでものびる柱面になり，負になると双曲面に変わる．楕円面になるのは，固有値がすべて正のときである．"],
  ["楕円面のいちばん長い軸は，どの固有値に対応するか．", "いちばん小さい固有値に対応する．半軸の長さは，固有値の平方根の逆数である．"],
  ["「球面の上での最大・最小」で，黒い点を動かして <i>f</i> が最大になる点を探せ．反対側の点での値はどうなるか．", "<i>f</i> は2次の項だけの式なので，反対側の点でも同じ値になる．だから，最大値をとる点は2つ(以上)ある．"]]
});
