SIMS.push({
  short: "極値の判定", title: "2変数関数の極値と判定式 H",
  lead: "<span class='m'><i>z</i> = <i>ax</i>² + <i>bxy</i> + <i>cy</i>²</span> の原点のまわりの形を見る．原点では <i>z<sub>x</sub></i> = <i>z<sub>y</sub></i> = 0 である．曲面は，指やマウスで回せる．",
  make(fig, side) {
    const p = { a: 1, b: 0, c: 1, th: 0 }, f = (x, y) => p.a * x * x + p.b * x * y + p.c * y * y, box = pair(fig);
    const sf = new Surface(box, { label: "曲面" }, f, (q, pr) => {
      const L = []; for (let i = -22; i <= 22; i++) { const x = i / 22 * Math.cos(p.th), y = i / 22 * Math.sin(p.th); L.push(pr(x, y, f(x, y) + 0.03)); } q.path(L, { c: COL.b, w: 3.5 }); q.dot(...pr(0, 0, 0), { c: COL.ink, r: 4 });
    });
    const ct = new Plot(box, { x: [-1.1, 1.1], y: [-1.1, 1.1], ratio: 1, equal: true, label: "等高線" }, q => q.clip(() => {
      for (const z of [-3, -2, -1.4, -0.9, -0.5, -0.2, 0.2, 0.5, 0.9, 1.4, 2, 3]) contour(q, f, z, { n: 70, c: z < 0 ? COL.b : COL.a, dash: z < 0 });
      const c = Math.cos(p.th), s = Math.sin(p.th); q.path([[-3 * c, -3 * s], [3 * c, 3 * s]], { c: COL.b, w: 3 }); q.dot(0, 0, { c: COL.ink });
    }));
    const cs = new Plot(fig, { x: [-1, 1], y: [-2, 2], ratio: 0.36, xl: "s", yl: "z", label: "切り口のグラフ" }, q => q.clip(() => { const k = f(Math.cos(p.th), Math.sin(p.th)); q.fn(s => k * s * s, -1, 1, { c: COL.b, w: 3 }); q.dot(0, 0, { c: COL.ink }); }));
    fig.append(el("div", { class: "key" }, "はじめの2つは，曲面と等高線(実線は z > 0，破線は z < 0)．その下は，太い線の向きに切った切り口のグラフ(s は原点からの距離)．"));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const { a, b, c } = p, H = 4 * a * c - b * b, k = f(Math.cos(p.th), Math.sin(p.th));
      const [t, w] = H > 1e-9 ? a > 0 ? ["極小", "どの向きに切っても，切り口は下に凸である．"] : ["極大", "どの向きに切っても，切り口は上に凸である．"] : H < -1e-9 ? ["極値をとらない(鞍点)", "向きによって，下に凸になったり上に凸になったりする．"] : ["H では判定できない", a === 0 && b === 0 && c === 0 ? "z = 0 の平面である．" : "切り口が水平な直線になる向きがある．z の値を直接調べる．"];
      res.innerHTML = `<div class="m"><i>z<sub>xx</sub></i> = ${num(2 * a)}，<i>z<sub>xy</sub></i> = ${num(b)}，<i>z<sub>yy</sub></i> = ${num(2 * c)}</div><div class="m"><i>H</i> = <i>z<sub>xx</sub>z<sub>yy</sub></i> − (<i>z<sub>xy</sub></i>)² = <b>${num(H)}</b></div><div><b>${t}</b></div><div>${w}</div><div>いまの向きの切り口：<span class="m"><i>z</i> = ${Math.abs(k) < 0.005 ? "0" : fmt(k) + "<i>s</i>²"}</span></div>`; sf.redraw(); ct.redraw(); cs.redraw();
    };
    for (const k of ["a", "b", "c"]) slider(side, `<i>${k}</i>`, k === "b" ? -3 : -2, k === "b" ? 3 : 2, 0.5, p[k], v => { p[k] = v; upd(); });
    const s = slider(side, "切る向き(°)", 0, 180, 1, 0, v => { p.th = v * Math.PI / 180; upd(); }), bb = el("div", { class: "btns" }); side.append(bb); let d = 0;
    player(bb, q => { d = (s.get() + q * 30 + (d % 1)) % 180; s.set(d); p.th = d * Math.PI / 180; upd(); }); side.append(res); upd();
  },
  qs: [["<i>a</i> = 1，<i>c</i> = 1 のまま <i>b</i> を大きくすると，極小でなくなるのはどこからか．", "<i>H</i> = 4 − <i>b</i>² なので，<i>b</i> = 2 で <i>H</i> = 0 になり，そこから先(<i>b</i> > 2)は鞍点になる．<i>b</i> = 2 のときは <i>z</i> = (<i>x</i> + <i>y</i>)² である．"],
  ["<i>z<sub>xx</sub></i> > 0，<i>z<sub>yy</sub></i> > 0 ならば必ず極小といえるか．", "いえない．<i>x</i> 軸，<i>y</i> 軸の向きの切り口は下に凸でも，ななめの向きで上に凸になることがある．例えば <i>a</i> = <i>c</i> = 1，<i>b</i> = 3 のとき，<i>H</i> = −5 で，135° の向きの切り口は上に凸である．"]]
});
