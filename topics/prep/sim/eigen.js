SIMS.push({
  short: "固有ベクトル", title: "1次変換と固有ベクトル",
  lead: `ベクトル <b class="m"><i>x</i></b>(青)を回して，行列 <i>A</i> をかけたベクトル <b class="m"><i>Ax</i></b>(赤)をくらべる．2つが同じ直線の上にならぶ向きが，固有ベクトルの向きである．図の中をおして動かしてもよい．`,
  make(fig, side) {
    const p = { a: 2, b: 1, c: 1, d: 2 }, sl = {}; let th = 0.35, show = false; const A = (x, y) => [p.a * x + p.b * y, p.c * x + p.d * y];
    const pl = new Plot(fig, { x: [-3.4, 3.4], y: [-3.4, 3.4], ratio: 0.85, equal: true, label: "ベクトル x と Ax" }, q => q.clip(() => {
      const U = [], V = []; for (let i = 0; i <= 120; i++) { const t = i * Math.PI / 60; U.push([Math.cos(t), Math.sin(t)]); V.push(A(Math.cos(t), Math.sin(t))); }
      q.path(U, { c: "#8fb3d9", w: 1.4 }); q.path(V, { c: "#e3a07e", w: 1.4, dash: [6, 4] });
      const e = eig2(p.a, p.b, p.c, p.d); if (show && !e.im) new Set(e.re).forEach(l => { const v = eigvec(p.a, p.b, p.c, p.d, l); if (v) q.path([[-9 * v[0], -9 * v[1]], [9 * v[0], 9 * v[1]]], { c: COL.c, w: 2, dash: [9, 5] }); });
      const u = [Math.cos(th), Math.sin(th)], v = A(...u); q.arrow(0, 0, ...v, { c: COL.b, w: 3, head: 13 }); q.arrow(0, 0, ...u, { c: COL.a, w: 4, head: 13 });
      q.text("Ax", ...v, { font: "italic bold 16px serif", c: COL.b, dx: 8, dy: -8 }); q.text("x", ...u, { font: "italic bold 16px serif", c: COL.a, dx: 6, dy: 14 });
    }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const u = [Math.cos(th), Math.sin(th)], v = A(...u), cr = Math.abs(u[0] * v[1] - u[1] * v[0]), k = u[0] * v[0] + u[1] * v[1], e = eig2(p.a, p.b, p.c, p.d), hit = cr < 0.02;
      const M = (a, b) => `(${fmt(a)}, ${fmt(b)})`;
      res.innerHTML = `<div class="m"><b class="m"><i>x</i></b> = ${M(...u)}，<b class="m"><i>Ax</i></b> = ${M(...v)}</div><div>${hit ? `<b>ほぼ同じ直線の上にある．</b><b class="m"><i>Ax</i></b> ≒ ${fmt(k)}<b class="m"><i>x</i></b>` : "同じ直線の上にはない．"}</div><div>固有方程式：<span class="m">${terms([[1, "<i>λ</i>²"], [-e.tr, "<i>λ</i>"], [e.det, ""]])} = 0</span></div>` +
        (show ? `<div>固有値：<span class="m"><i>λ</i> = ${eigText(e)}</span>${e.im ? "．実数の固有ベクトルはない．" : ""}</div>` : ""); pl.redraw();
    };
    const ang = slider(side, `<b class="m"><i>x</i></b> の向き(°)`, 0, 360, 1, 20, v => { th = v * Math.PI / 180; upd(); });
    pl.drag((x, y) => { th = Math.atan2(y, x); ang.set(Math.round((th * 180 / Math.PI + 360) % 360)); upd(); });
    const b = el("div", { class: "btns" }); side.append(b); player(b, d => { th = (th + d * 0.7) % (2 * Math.PI); ang.set(Math.round(((th * 180 / Math.PI) % 360 + 360) % 360)); upd(); });
    check(side, "固有ベクトルの向きと固有値を表示する", false, v => { show = v; upd(); });
    side.append(el("div", { class: "key", html: `行列 <i>A</i> の成分(上の行が <i>a</i>，<i>b</i>，下の行が <i>c</i>，<i>d</i>)` }));
    for (const k of ["a", "b", "c", "d"]) sl[k] = slider(side, `<i>${k}</i>`, -3, 3, 0.5, p[k], v => { p[k] = v; upd(); }); side.append(res); th = 20 * Math.PI / 180; upd();
  },
  qs: [["はじめの行列(<i>a</i> = <i>d</i> = 2，<i>b</i> = <i>c</i> = 1)で，2つのベクトルが同じ直線の上にならぶ向きを探せ．", "45°(225°)のとき <b class='m'><i>Ax</i></b> = 3<b class='m'><i>x</i></b>，135°(315°)のとき <b class='m'><i>Ax</i></b> = <b class='m'><i>x</i></b> となる．固有値は 1 と 3 で，2つの固有ベクトルは垂直である(対称行列だから)．"],
  ["<i>a</i> = <i>d</i> = 0，<i>b</i> = −1，<i>c</i> = 1 とすると，ならぶ向きはあるか．", "ない．90° の回転を表す行列なので，どの向きのベクトルも向きが変わる．固有値は ±<i>i</i> で，実数ではない．"]]
});
