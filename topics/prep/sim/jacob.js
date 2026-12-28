SIMS.push({
  short: "変数変換", title: "重積分の変数変換とヤコビアン",
  lead: "<i>uv</i> 平面の長方形の小さなます目が，<i>xy</i> 平面でどのような形に移るかを見る．面積が何倍になるかを表すのが，ヤコビアンの絶対値である．",
  make(fig, side) {
    const P = Math.PI, u = "<i>u</i>", v = "<i>v</i>", x = "<i>x</i>", y = "<i>y</i>", M = [
      { n: "極座標 x = r cos θ，y = r sin θ", l: ["r", "θ"], u: [0, 2], v: [0, 2 * P], X: (r, t) => [r * Math.cos(t), r * Math.sin(t)], J: r => r, e: `${x} = <i>r</i> cos <i>θ</i>，${y} = <i>r</i> sin <i>θ</i>`, je: "<i>r</i>", b: [[-2.2, 2.2], [-2.2, 2.2]] },
      { n: "楕円 x = 2r cos θ，y = r sin θ", l: ["r", "θ"], u: [0, 1], v: [0, 2 * P], X: (r, t) => [2 * r * Math.cos(t), r * Math.sin(t)], J: r => 2 * r, e: `${x} = 2<i>r</i> cos <i>θ</i>，${y} = <i>r</i> sin <i>θ</i>`, je: "2<i>r</i>", b: [[-2.2, 2.2], [-2.2, 2.2]] },
      { n: "1次変換 u = x + y，v = x − y", l: ["u", "v"], u: [0, 2], v: [-1, 1], X: (u, v) => [(u + v) / 2, (u - v) / 2], J: () => 0.5, e: `${u} = ${x} + ${y}，${v} = ${x} − ${y}`, je: frac("1", "2"), b: [[-0.8, 1.8], [-0.8, 1.8]] },
      { n: "u = xy，v = y/x", l: ["u", "v"], u: [1, 3], v: [0.5, 2.5], X: (u, v) => [Math.sqrt(u / v), Math.sqrt(u * v)], J: (u, v) => 1 / 2 / v, e: `${u} = ${x}${y}，${v} = ${frac(y, x)}(${x} &gt; 0，${y} &gt; 0)`, je: frac("1", "2" + v), b: [[-0.1, 3], [-0.1, 3]] }];
    let m = M[0], s = 0.6, t = 0.15, h = 0.1; const U = z => m.u[0] + z * (m.u[1] - m.u[0]), V = z => m.v[0] + z * (m.v[1] - m.v[0]), dV = () => V(1) - V(0), dU = () => U(1) - U(0);
    const cell = () => { const a = Math.min(s, 1 - h), b = Math.min(t, 1 - h); return [a, b, a + h, b + h]; }, edge = (a, b, c, d) => { const L = [], n = 24; for (let i = 0; i < n; i++) L.push([a + (c - a) * i / n, b]); for (let i = 0; i < n; i++) L.push([c, b + (d - b) * i / n]); for (let i = 0; i < n; i++) L.push([c - (c - a) * i / n, d]); for (let i = 0; i < n; i++) L.push([a, d - (d - b) * i / n]); return L.map(([p, q]) => [U(p), V(q)]); };
    const draw = map => g => g.clip(() => {
      for (let i = 0; i <= 10; i++) { const A = [], B = []; for (let j = 0; j <= 60; j++) { A.push(map(U(i / 10), V(j / 60))); B.push(map(U(j / 60), V(i / 10))); } g.path(A, { c: "#9dbbdc", w: i % 10 ? 1 : 2 }); g.path(B, { c: "#a8cdb3", w: i % 10 ? 1 : 2 }); }
      g.path(edge(...cell()).map(q => map(...q)), { c: COL.b, fill: "rgba(194,65,12,.4)", w: 2 });
    });
    const box = pair(fig), a = new Plot(box, { ratio: 1, label: "uv 平面" }, draw((p, q) => [p, q])), b = new Plot(box, { ratio: 1, equal: true, label: "xy 平面" }, draw((p, q) => m.X(p, q)));
    fig.append(el("div", { class: "key" }, "はじめの図がもとの平面，次の図が xy 平面．赤いますどうし，同じ色の線どうしが対応する．"));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      a.x = [U(0) - 0.08 * dU(), U(1) + 0.08 * dU()]; a.y = [V(0) - 0.06 * dV(), V(1) + 0.08 * dV()]; [a.xl, a.yl] = m.l; [b.x, b.y] = m.b; const [p, q, r, w] = cell(), S = h * dU() * h * dV(), E = edge(p, q, r, w).map(z => m.X(...z)); let A = 0; E.forEach(([x, y], i) => { const [z, w] = E[(i + 1) % E.length]; A += x * w - z * y; }); A = Math.abs(A) / 2;
      const c = U((p + r) / 2), d = V((q + w) / 2), [l, k] = m.l; res.innerHTML = `<div class="m">${m.e}</div><div>赤いますの面積：もとの平面で ${fmt(S, 4)}，<i>xy</i> 平面で ${fmt(A, 4)}</div><div>面積の比：<b>${fmt(A / S, 3)}</b></div><div>ますの中心(<i>${l}</i> = ${fmt(c)}，<i>${k}</i> = ${fmt(d)})でのヤコビアンの絶対値：<span class="m">${m.je} = <b>${fmt(m.J(c, d), 3)}</b></span></div><div class="m">d${x} d${y} = ${m.je} d<i>${l}</i> d<i>${k}</i></div>`; a.redraw(); b.redraw();
    };
    choice(side, "変数変換", M.map(q => q.n), i => { m = M[i]; upd(); });
    const A = slider(side, "ますの位置(よこ)", 0, 0.95, 0.01, s, v => { s = v; upd(); }), B = slider(side, "ますの位置(たて)", 0, 0.95, 0.01, t, v => { t = v; upd(); }); slider(side, "ますの大きさ", 0.02, 0.3, 0.01, h, v => { h = v; upd(); }); const bb = el("div", { class: "btns" }); side.append(bb);
    player(bb, d => { t += d * 0.2; if (t > 1 - h) { t = 0; s = s + h > 0.99 - h ? 0 : s + h; A.set(s); } B.set(t); upd(); }); side.append(res); upd();
  },
  qs: [["極座標で，原点に近いますほど <i>xy</i> 平面での面積が小さいのはなぜか．", "円の弧の長さが <i>r</i> に比例するからである．ますは，ほぼ d<i>r</i> と <i>r</i> d<i>θ</i> を2辺とする長方形なので，面積は <i>r</i> d<i>r</i> d<i>θ</i> になる．"],
  ["<i>u</i> = <i>xy</i>，<i>v</i> = <i>y</i>/<i>x</i> のとき，∂(<i>u</i>, <i>v</i>)/∂(<i>x</i>, <i>y</i>) を計算し，図の値とくらべよ．", "<i>y</i> · (1/<i>x</i>) − <i>x</i> · (−<i>y</i>/<i>x</i>²) = 2<i>y</i>/<i>x</i> = 2<i>v</i> である．d<i>x</i> d<i>y</i> にかけるのは，その逆数 1/(2<i>v</i>) である．"],
  ["ますを大きくすると，面積の比とヤコビアンの値はぴったり合うか．", "1次変換では，いつもぴったり合う．<i>u</i> = <i>xy</i>，<i>v</i> = <i>y</i>/<i>x</i> では，ますの中でヤコビアンの値が変わるので少しずれ，ますを小さくすると近づく．極座標では <i>r</i> の1次式なので，ますの中心の値と合う．"]]
});
