SIMS.push({
  short: "2変数の極限", title: "2変数関数の極限と近づき方",
  lead: "点 (<i>x</i>, <i>y</i>) を原点に近づけるとき，近づき方によって値が変わるかどうかを調べる．どの近づき方でも同じ値に近づくときだけ，極限がある．",
  make(fig, side) {
    const x = "<i>x</i>", y = "<i>y</i>", F = [
      { n: "xy / (x² + y²)", e: frac(x + y, `${x}² + ${y}²`), f: (x, y) => x * y / (x * x + y * y), sz: 0.9, zc: 0.7, yr: [-0.6, 0.6], c: "<b>極限はない．</b>直線の向きによって，近づく値がちがう．", p: `極座標で表すと cos <i>θ</i> sin <i>θ</i> となり，<i>r</i> が残らない．` },
      { n: "x²y / (x⁴ + y²)", e: frac(`${x}²${y}`, `${x}⁴ + ${y}²`), f: (x, y) => x * x * y / (x ** 4 + y * y), sz: 0.9, zc: 0.7, yr: [-0.6, 0.6], c: `<b>極限はない．</b>どの直線にそっても 0 に近づくが，放物線 ${y} = <i>c</i>${x}² にそうと別の値に近づく．`, p: "直線だけを調べて「極限は 0」と答えてはいけない例である．" },
      { n: "x²y² / (x² + y²)", e: frac(`${x}²${y}²`, `${x}² + ${y}²`), f: (x, y) => x * x * y * y / (x * x + y * y), sz: 1.6, zc: 0.4, yr: [-0.1, 0.4], c: "<b>極限は 0 である．</b>", p: "極座標で表すと <i>r</i>² cos² <i>θ</i> sin² <i>θ</i> で，絶対値は <i>r</i>² 以下なので，向きによらず 0 に近づく．" },
      { n: "(x³ + y³) / (x² + y²)", e: frac(`${x}³ + ${y}³`, `${x}² + ${y}²`), f: (x, y) => (x ** 3 + y ** 3) / (x * x + y * y), sz: 0.6, zc: 1, yr: [-1.2, 1.2], c: "<b>極限は 0 である．</b><i>f</i>(0, 0) = 0 と決めれば，原点で連続になる．", p: "ただし，切り口の傾きが向きによってちがい，1つの平面で近似できないので，原点で全微分可能ではない．" }];
    let q = F[0], th = Math.PI / 6, c = 1, par = false, t = 0.8; const at = s => par ? [s, c * s * s] : [s * Math.cos(th), s * Math.sin(th)], val = s => q.f(...at(s)), end = () => par ? 0.99 / Math.max(1, Math.sqrt((1 + Math.sqrt(1 + 4 * c * c)) / 2)) : 1;
    const box = pair(fig), sf = new Surface(box, { inner: 0.03, label: "曲面" }, (x, y) => q.f(x, y), (g, pr) => {
      for (const s of [1, -1]) { const L = []; for (let i = 0; i <= 60; i++) { const u = s * end() * (0.02 + 0.98 * i / 60), [a, b] = at(u); L.push(pr(a, b, q.f(a, b) + 0.02)); } g.path(L, { c: s > 0 ? COL.b : "#e3a07e", w: 3 }); }
      const [a, b] = at(t * end()); g.dot(...pr(a, b, q.f(a, b) + 0.02), { r: 6 });
    });
    const xy = new Plot(box, { x: [-1.1, 1.1], y: [-1.1, 1.1], ratio: 1, equal: true, label: "近づき方" }, g => g.clip(() => {
      for (let k = -6; k <= 6; k++) contour(g, (x, y) => x || y ? q.f(x, y) : 0, (k + 0.02) * q.zc / 5, { c: k < 0 ? "#dfa78a" : "#9dbbdc", w: 1.1 }); const L = []; for (let i = -60; i <= 60; i++) L.push(at(i / 60 * 1.6)); g.path(L, { c: COL.b, w: 2.5 }); g.dot(0, 0, { c: "#fff", r: 5 }); g.dot(...at(t * end()), { r: 6 });
      const C = [], r = Math.hypot(...at(t * end())); for (let i = 0; i <= 80; i++) C.push([r * Math.cos(i * Math.PI / 40), r * Math.sin(i * Math.PI / 40)]); g.path(C, { c: COL.c, w: 1.4, dash: [4, 4] });
    }));
    const gr = new Plot(fig, { x: [-1, 1], ratio: 0.34, xl: "t", yl: "f", label: "近づき方にそった値" }, g => g.clip(() => { const e = end(); g.fn(s => val(s * e), 0.004, 1, { c: COL.b, w: 2.5 }); g.fn(s => val(s * e), -1, -0.004, { c: "#e3a07e", w: 2.5 }); g.path([[t, g.yr[0]], [t, g.yr[1]]], { c: COL.sub, w: 1, dash: [3, 3] }); g.dot(t, val(t * e), {}); }));
    fig.append(el("div", { class: "key" }, "はじめの2つは，曲面(回せる)と，平面の上の近づき方．その下は，赤い線にそって動いたときの f の値(t = 0 が原点)．"));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      sf.sz = q.sz; sf.zc = q.zc; gr.y = q.yr; const p = at(t * end()), r = Math.hypot(...p); let M = 0; for (let i = 0; i < 7200; i++) M = Math.max(M, Math.abs(q.f(r * Math.cos(i * Math.PI / 3600), r * Math.sin(i * Math.PI / 3600))));
      res.innerHTML = `<div class="m"><i>f</i>(${x}, ${y}) = ${q.e}</div><div>いまの点での値：<b>${fmt(q.f(...p), 4)}</b></div><div>この近づき方で，近づく値：<b>${fmt(val(1e-7), 3)}</b></div><div>原点から同じ距離 <i>r</i> = ${fmt(r)} の円(緑)の上での |<i>f</i>| の最大値：<b>${fmt(M, 4)}</b></div><div>${q.c}${q.p}</div>`; sf.redraw(); xy.redraw(); gr.redraw();
    };
    choice(side, "関数", F.map(f => f.n), i => { q = F[i]; upd(); }); choice(side, "近づき方", ["直線にそって", "放物線 y = cx² にそって"], i => { par = !!i; sync(); upd(); });
    const A = slider(side, "直線の向き(°)", 0, 180, 1, 30, v => { th = v * Math.PI / 180; upd(); }), B = slider(side, "放物線の <i>c</i>", -3, 3, 0.1, 1, v => { c = v; upd(); }), sync = () => { A.show(!par); B.show(par); }; sync();
    const T = slider(side, "原点までの <i>t</i>", 0.01, 1, 0.01, t, v => { t = v; upd(); }), b = el("div", { class: "btns" }); side.append(b);
    player(b, d => { t = t <= 0.011 ? 1 : Math.max(0.01, t - d * 0.3); T.set(t); upd(); return t > 0.011; }); side.append(res); upd();
  },
  qs: [["<i>xy</i>/(<i>x</i>² + <i>y</i>²) で，直線の向きを 45° と 0° にすると，それぞれどの値に近づくか．", "45° では 1/2，0° では 0 である．2つの値がちがうので，極限はない．極限がないことは，このように2つの近づき方を示せばいえる．"],
  ["極限が 0 であることを示すには，たくさんの直線を調べればよいか．", "いくら調べても示したことにならない．|<i>f</i>| が，向きによらない式(例えば <i>r</i>²)以下であることを示し，はさみうちを使う．緑の円の上の最大値が 0 に近づくことが，それにあたる．"]]
});
