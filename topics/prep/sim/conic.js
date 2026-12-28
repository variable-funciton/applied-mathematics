SIMS.push({
  short: "2次曲線の標準形", title: "2次曲線の標準形と2次形式の最大・最小",
  lead: "<span class='m'><i>ax</i>² + <i>bxy</i> + <i>cy</i>² = 4</span> の座標軸を回して，新しい座標 (<i>X</i>, <i>Y</i>) で表す．<i>XY</i> の項が消える角を見つけると，標準形になる．",
  make(fig, side) {
    const p = { a: 3, b: 2, c: 3, th: 0 }, f = (x, y) => p.a * x * x + p.b * x * y + p.c * y * y, on = t => f(Math.cos(t), Math.sin(t));
    const pl = new Plot(fig, { x: [-3, 3], y: [-3, 3], ratio: 0.8, equal: true, label: "2次曲線と回した座標軸" }, g => g.clip(() => {
      contour(g, f, 4, { n: 160, w: 3 }); const c = Math.cos(p.th), s = Math.sin(p.th); g.arrow(-9 * c, -9 * s, 2.7 * c, 2.7 * s, { c: COL.b, w: 1.8 }); g.arrow(9 * s, -9 * c, -2.6 * s, 2.6 * c, { c: COL.c, w: 1.8 }); g.text("X", 2.75 * c, 2.75 * s, { c: COL.b, dy: -10 }); g.text("Y", -2.65 * s, 2.65 * c, { c: COL.c, dx: 8 });
    }));
    const gr = new Plot(fig, { x: [0, 180], ratio: 0.34, xt: 30, xl: "向き(°)", yl: "f", label: "単位円の上での値" }, g => g.clip(() => { g.fn(t => on(t * Math.PI / 180), 0, 180, { w: 2.5 }); const d = p.th * 180 / Math.PI; for (const [z, c] of [[d % 180, COL.b], [(d + 90) % 180, COL.c]]) { g.path([[z, 0], [z, on(z * Math.PI / 180)]], { c, w: 2.5 }); g.dot(z, on(z * Math.PI / 180), { c }); } }));
    fig.append(el("div", { class: "key" }, "下のグラフ：単位円の上(x² + y² = 1)での 2次形式の値．赤い点が X 軸の向き，緑の点が Y 軸の向き．"));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const { a, b, c, th } = p, C = Math.cos(th), S = Math.sin(th), A = a * C * C + b * C * S + c * S * S, B = 2 * (c - a) * C * S + b * (C * C - S * S), D = a * S * S - b * C * S + c * C * C, e = eig2(a, b / 2, b / 2, c), [l, m] = e.re, z = v => Math.abs(v) < 0.005 ? 0 : +v.toFixed(2);
      const k = Math.abs(l) < 1e-9 || Math.abs(m) < 1e-9 ? (Math.max(l, m) > 1e-9 ? "平行な2直線" : "曲線はない") : l > 0 ? (Math.abs(l - m) < 1e-9 ? "円" : "楕円") : m > 0 ? "双曲線" : "曲線はない(左辺がつねに 0 以下)";
      res.innerHTML = `<div class="m">${terms([[z(A), "<i>X</i>²"], [z(B), "<i>XY</i>"], [z(D), "<i>Y</i>²"]])} = 4</div><div>${Math.abs(B) < 0.02 ? "<b><i>XY</i> の項が消えた(標準形)．</b>" : "<i>XY</i> の項が残っている．"}</div><div>対称行列 <span class="m">( ${num(a)}，${num(b / 2)} ; ${num(b / 2)}，${num(c)} )</span> の固有値：<b>${eigText(e)}</b></div><div>単位円の上での最小値 ${fmt(l)}，最大値 ${fmt(m)}</div><div>曲線の種類：<b>${k}</b></div>`;
      const h = Math.max(0.5, m - l); gr.y = [Math.min(0, l) - 0.1 * h, Math.max(0, m) + 0.15 * h]; pl.redraw(); gr.redraw();
    };
    for (const k of ["a", "b", "c"]) slider(side, `<i>${k}</i>`, k === "b" ? -6 : -4, k === "b" ? 6 : 4, 0.5, p[k], v => { p[k] = v; upd(); });
    const T = slider(side, "回す角(°)", 0, 90, 0.5, 0, v => { p.th = v * Math.PI / 180; upd(); }), b = el("div", { class: "btns" }); side.append(b);
    button(b, "XY の項が消える角にする", () => { let t = 0.5 * Math.atan2(p.b, p.a - p.c); if (t < 0) t += Math.PI / 2; p.th = t; T.set(t * 180 / Math.PI); upd(); }); side.append(res); upd();
  },
  qs: [["標準形の <i>X</i>² と <i>Y</i>² の係数は，対称行列の何と一致するか．", "固有値と一致する．軸の向きは，固有ベクトルの向きである．下のグラフでは，値が最大・最小になる向きにあたる．"],
  ["<i>a</i> = <i>c</i> = 3 のまま <i>b</i> を大きくすると，楕円はいつ双曲線に変わるか．", "固有値は 3 ± <i>b</i>/2 なので，<i>b</i> = 6 のとき固有値の1つが 0 になり，平行な2直線になる．それより大きいと，固有値の符号が正と負になり，双曲線になる．"],
  ["固有値の積 <i>ac</i> − <i>b</i>²/4 が正なら，必ず楕円(円)か．", "固有値がどちらも正なら楕円(円)だが，どちらも負のときは左辺が正にならないので，右辺が 4 の曲線はない．"]]
});
