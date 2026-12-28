SIMS.push({
  short: "積分順序の変更", title: "2重積分の積分順序の変更",
  lead: "同じ領域 <i>D</i> を，たてに切るか，よこに切るかで，累次積分の範囲の書き方が変わる．スライダーを動かして，切り口の線分がどこからどこまで動くかを見る．",
  make(fig, side) {
    const S = "√", R = [
      { n: "y = x² と y = x で囲まれた領域", v: [x => x * x, x => x], h: [y => y, y => Math.sqrt(y)], tv: ["<i>x</i>²", "<i>x</i>"], th: ["<i>y</i>", "√<i>y</i>"], A: "1/6" },
      { n: "0 ≦ x ≦ 1，x ≦ y ≦ 1(三角形)", v: [x => x, () => 1], h: [() => 0, y => y], tv: ["<i>x</i>", "1"], th: ["0", "<i>y</i>"], A: "1/2" },
      { n: "0 ≦ x ≦ 1，√x ≦ y ≦ 1", v: [x => Math.sqrt(x), () => 1], h: [() => 0, y => y * y], tv: ["√<i>x</i>", "1"], th: ["0", "<i>y</i>²"], A: "1/3" }];
    let r = R[0], V = true, s = 0.5;
    const pl = new Plot(fig, { x: [-0.1, 1.15], y: [-0.1, 1.12], ratio: 0.8, equal: true, label: "積分する領域と切り口" }, q => {
      const [f, g] = V ? r.v : r.h, E = (a, b) => { const P = []; for (let i = 0; i <= 160; i++) { const u = a + (b - a) * i / 160; P.push([u, f(u)]); } for (let i = 160; i >= 0; i--) { const u = a + (b - a) * i / 160; P.push([u, g(u)]); } return V ? P : P.map(([a, b]) => [b, a]); };
      q.path(E(0, 1), { fill: "rgba(120,135,150,.13)", c: COL.ink, w: 2 }); q.path(E(0, s), { fill: COL.fill, c: "none" });
      const a = V ? [s, f(s)] : [f(s), s], b = V ? [s, g(s)] : [g(s), s], z = V ? [s, 0] : [0, s];
      q.path([z, a], { c: COL.sub, w: 1.2, dash: [4, 4] }); q.path([a, b], { c: COL.b, w: 5 }); q.dot(...a, { c: COL.b }); q.dot(...b, { c: COL.b });
      q.text(V ? "x" : "y", ...z, { c: COL.b, dy: V ? 12 : 0, dx: V ? 0 : -14, al: "center" }); q.text("D", 0.03, 1.05, {});
    });
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const [a, b] = V ? r.tv : r.th, [f, g] = V ? r.v : r.h, u = V ? "x" : "y", w = V ? "y" : "x"; let A = 0; const n = 400;
      for (let i = 0; i < n; i++) { const q = s * (i + 0.5) / n; A += (g(q) - f(q)) * s / n; }
      const I = (lo, hi) => `<span style="font-size:1.5em">∫</span><span class="fr" style="line-height:1.5"><span style="border:0">${hi}</span><span>${lo}</span></span>`;
      res.innerHTML = `<div><b>先に <i>${w}</i> で積分する(${V ? "たて" : "よこ"}に切る)</b></div><div><i>D</i>：<span class="m">0 ≦ <i>${u}</i> ≦ 1，${a} ≦ <i>${w}</i> ≦ ${b}</span></div>` +
        `<div class="m">${I(0, 1)}( ${I(a, b)} <i>f</i>(<i>x</i>, <i>y</i>) d<i>${w}</i> ) d<i>${u}</i></div><div><i>${u}</i> = ${fmt(s)} のとき，<i>${w}</i> は <b>${fmt(f(s))}</b> から <b>${fmt(g(s))}</b> まで動く．</div><div>ぬった部分の面積：${fmt(A, 3)}(<i>D</i> 全体は ${r.A})</div>`; pl.redraw();
    };
    choice(side, "領域", R.map(q => q.n), i => { r = R[i]; upd(); });
    choice(side, "積分の順序", ["先に y で積分する(たてに切る)", "先に x で積分する(よこに切る)"], i => { V = !i; upd(); });
    const sl = slider(side, "切る位置", 0, 1, 0.01, s, v => { s = v; upd(); }), b = el("div", { class: "btns" }); side.append(b);
    player(b, d => { s = s >= 1 ? 0 : Math.min(1, s + d / 5); sl.set(s); upd(); return s < 1; }); side.append(res); upd();
  },
  qs: [["領域「<i>x</i> ≦ <i>y</i> ≦ 1」で <span class='m'><i>e</i><sup><i>y</i>²</sup></span> を積分するとき，どちらの順序なら計算できるか．", "先に <i>x</i> で積分する．<i>e</i><sup><i>y</i>²</sup> は <i>x</i> については定数なので，内側の積分は <i>y</i><i>e</i><sup><i>y</i>²</sup> となり，<i>t</i> = <i>y</i>² とおいて計算できる．"],
  ["どちらの順序でも，最後まで動かしたときの面積が同じになるのはなぜか．", "同じ領域を，切る向きを変えてぬりつぶしているだけなので，ぬった部分の合計は等しい．"]]
});
