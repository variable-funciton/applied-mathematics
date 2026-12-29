SIMS.push({
  short: "線積分と面積分", title: "らせんに沿う線積分と球面での面積分",
  lead: "ベクトル場の中を曲線に沿って進むときの線積分と，球面を通りぬける量を表す面積分を，矢印の向きで見る．",
  make(fig, side) {
    const p = Object.assign({ a: 2, b: 1, k: 1, e: 1, T: 2, hemi: false, R: 2, F: [1, 1, 2, 0, 0, 0] }, window.PRESET), F = p.hemi ? ([x, y, z]) => [p.F[0] * y + p.F[2] * z * z, p.F[1] * x + p.F[3] * y * z, p.F[5] * z + p.F[4] * x * y] : ([x, y, z]) => [p.F[0] * x + p.F[3] * y * z, p.F[1] * y + p.F[4] * z * x, p.F[2] * z + p.F[5] * x * y], rot = ([x, y, z]) => [p.F[4] * x - p.F[3] * y, 2 * p.F[2] * z - p.F[4] * y, p.F[1] - p.F[0]]; let mode = 0, t = 0.8, val = false, nrm = false; const TT = p.T * Math.PI, u1 = v => mul(v, 1 / (norm(v) || 1));
    const c = t => [p.a * Math.cos(t), p.a * Math.sin(t), p.b * t], dc = t => [-p.a * Math.sin(t), p.a * Math.cos(t), p.b], Gf = ([x, y, z]) => [-p.k * y, p.k * x, p.e * z], kx = 1.5 / p.a, kz = 2.6 / (p.b * TT), S1 = ([x, y, z]) => [x * kx, y * kx, z * kz - 1.1], D1 = v => u1([v[0] * kx, v[1] * kx, v[2] * kz]);
    const sp = new Space(fig, { size: 2.2, ratio: 0.82, len: 0, label: "ベクトル場" }, q => {
      const ax = (O, L) => ["x", "y", "z"].forEach((n, i) => { const f = [...O]; f[i] += L[i]; q.arrow3(O, f, { c: COL.axis, w: 1.2, head: 8 }); q.text3(n, f, { dx: 5, dy: -5, c: COL.sub }); });
      if (mode === 0) {
        ax([0, 0, -1.1], [2.1, 2.1, 3]); const L = []; for (let i = 0; i <= 120; i++) L.push(S1(c(TT * i / 120))); q.line(L, { c: "#9db7d6", w: 3 }); const n = Math.max(1, Math.round(120 * t / TT)); q.line(L.slice(0, n + 1), { c: COL.a, w: 4.5, up: 0.02 });
        for (let i = 0; i <= 8; i++) { const s = TT * i / 8, P = S1(c(s)), g = Gf(c(s)); if (norm(g) > 1e-9) q.arrow3(P, add(P, D1(g), 0.55), { c: "#e8a07c", w: 1.8, head: 8 }); }
        const P = S1(c(t)), g = Gf(c(t)); q.arrow3(P, add(P, D1(dc(t)), 0.9), { c: COL.c, w: 3.5, up: 0.05 }); if (norm(g) > 1e-9) { q.arrow3(P, add(P, D1(g), 0.9), { c: COL.b, w: 3.5, up: 0.05 }); q.text3("G", add(P, D1(g), 0.95), { c: COL.b, dx: 6, dy: -6, font: "italic bold 16px serif" }); } q.dot3(P, { c: COL.ink, up: 0.1 }); return;
      }
      const s = 1.35; ax([0, 0, 0], [2.1, 2.1, 2.1]); const N = p.hemi ? 6 : 12, X = (i, j) => { const a = Math.PI * i / 12, b = Math.PI * j / 12; return [Math.sin(a) * Math.cos(b), Math.sin(a) * Math.sin(b), Math.cos(a)]; };
      for (let i = 0; i < N; i++) for (let j = 0; j < 24; j++) q.poly((i === 0 ? [X(1, j), X(1, j + 1), X(0, j)] : [X(i, j), X(i + 1, j), X(i + 1, j + 1), X(i, j + 1)].filter((v, h) => i < 11 || h !== 2)).map(v => mul(v, s)), [70, 140, 220], { al: 0.22, edge: "rgba(70,140,220,.35)", w: 0.5 });
      const W = p.hemi ? rot : F, E = []; for (const i of p.hemi ? [0, 2, 4] : [0, 2, 4, 6, 8, 10, 12]) for (let j = 0; j < 24; j += i % 12 === 0 ? 24 : 4) E.push(X(i, j + (i % 4 ? 2 : 0))); const m = Math.max(...E.map(n => norm(W(mul(n, p.R))))) || 1;
      for (const n of E) { const w = W(mul(n, p.R)), P = mul(n, s), o = dot(w, n); if (nrm) q.arrow3(P, mul(n, s + 0.4), { c: COL.sub, w: 1.5, head: 7 }); if (norm(w) > 1e-9) { const f = mul(w, 0.75 / m); o >= 0 ? q.arrow3(P, add(P, f), { c: COL.b, w: 2.5, head: 9 }) : q.arrow3(add(P, f, -1), P, { c: COL.a, w: 2.5, head: 9 }); } }
      if (p.hemi) { const r = u => mul([Math.cos(u), Math.sin(u), 0], s), L = []; for (let i = 0; i <= 72; i++) L.push(r(Math.PI * i / 36)); q.line(L, { c: COL.c, w: 3.5, up: 0.03 }); const w = 2 * Math.PI * t / TT, P = r(w); q.arrow3(P, add(P, [-Math.sin(w), Math.cos(w), 0], 0.6), { c: COL.c, w: 3.5, up: 0.05 }); q.dot3(P, { c: COL.ink, r: 4 }); q.text3("C₀", r(5.2), { c: COL.c, dx: 6, dy: 12 }); }
    });
    const key = el("div", { class: "key" }), res = el("div", { class: "res", "aria-live": "polite" }); fig.append(key);
    const upd = () => {
      if (mode === 0) {
        const f = u => dot(Gf(c(u)), dc(u)), v = f(t); key.textContent = "青い曲線：進んだ道．緑の矢印：進む向き．赤い矢印：その点での G の向き(長さはそろえてある)．z 軸の目もりは変えてある．";
        res.innerHTML = `<div class="m"><b><i>G</i></b> = (${terms([[-p.k, "<i>y</i>"]])}, ${terms([[p.k, "<i>x</i>"]])}, ${terms([[p.e, "<i>z</i>"]])})</div><div>この点では，<b><i>G</i></b> は進む向きと<b>${v > 1e-9 ? "同じ側を向く(内積は正)" : v < -1e-9 ? "反対の側を向く(内積は負)" : "垂直(内積は 0)"}</b>．</div>` + (val ? `<div>内積 = ${fmt(v)}，ここまでの線積分 = ${fmt(simpson(f, 0, Math.max(t, 1e-6)))}</div><div>終点までの線積分 = <b>${fmt(simpson(f, 0, TT))}</b></div>` : "");
      } else if (p.hemi) {
        key.textContent = "矢印：回転 ∇ × F の向き．赤：面を下から上へぬける．青：上から下へぬける．緑の円：ふちの曲線 C₀．"; const I = (p.F[1] - p.F[0]) * Math.PI * p.R ** 2;
        res.innerHTML = `<div>半球面(半径 ${num(p.R)})を通りぬける回転の量は，ふちを1周する線積分と等しい．</div>` + (val ? `<div>面積分 = ふちの線積分 = <b>${fmt(I)}</b></div>` : "");
      } else {
        key.textContent = "矢印：球面の上での F．赤：外へ出る．青：中へ入る．"; const I = (p.F[0] + p.F[1] + p.F[2]) * 4 / 3 * Math.PI * p.R ** 3;
        res.innerHTML = `<div>球面(半径 ${num(p.R)})から外へ出る量の合計は，中の発散の合計と等しい．</div>` + (val ? `<div>面積分 = <b>${fmt(I)}</b></div>` : "");
      } sp.redraw();
    };
    choice(side, "見る場面", ["らせんに沿う線積分", p.hemi ? "半球面とふちの円(ストークスの定理)" : "球面から出る量(発散定理)"], i => { mode = i; [K, E1].forEach(s => s.show(i === 0)); Ts.show(i === 0 || p.hemi); upd(); });
    const Ts = slider(side, "点を動かす <i>t</i>", 0, +TT.toFixed(2), 0.01, t, v => { t = v; upd(); }), b = el("div", { class: "btns" }); side.append(b); player(b, h => { t += h * TT / 6; if (t > TT) t = 0; Ts.set(t); upd(); });
    const K = slider(side, "<b><i>G</i></b> の回る強さ", -3, 3, 1, p.k, v => { p.k = v; upd(); }), E1 = slider(side, "<b><i>G</i></b> の <i>z</i> の係数", -4, 4, 1, p.e, v => { p.e = v; upd(); }); check(side, "単位法線ベクトルを表示(面積分)", nrm, v => { nrm = v; upd(); }); check(side, "値を表示(答えも出る)", val, v => { val = v; upd(); }); side.append(res); upd();
  },
  qs: [["<b><i>G</i></b> の回る強さを負にすると，線積分の値はどうなるか．", "赤い矢印が，進む向きと反対の側を向くところがふえるので，線積分は小さくなる．回る部分からの分は，正の数から負の数に変わる．"],
  ["線積分の値は，内積の何を表しているか．", "曲線の上の各点での内積 <b><i>G</i></b> · d<b><i>r</i></b>/d<i>t</i> を，はじめから終わりまでたし合わせたものである．"],
  ["(面積分)法線ベクトルと矢印の向きが同じ側のとき，面積分には正の量が加わるか，負の量が加わるか．", "正の量が加わる．法線ベクトルと反対の側を向くところでは，負の量が加わる．法線ベクトルの向きを逆にとると，面積分の符号が変わる．"]]
});
