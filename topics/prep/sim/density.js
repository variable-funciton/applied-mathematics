SIMS.push({
  short: "確率密度関数", title: "確率密度関数と確率",
  lead: "連続型の確率変数 <i>X</i> では，確率はグラフの下の面積で表される．<i>a</i> と <i>b</i> を動かして，<span class='m'><i>P</i>(<i>a</i> ≦ <i>X</i> ≦ <i>b</i>)</span> を見る．下のグラフは，分布関数 <span class='m'><i>F</i>(<i>x</i>) = <i>P</i>(<i>X</i> ≦ <i>x</i>)</span> である．",
  make(fig, side) {
    const p = { mu: 0, sg: 1, l: 1, al: 0, be: 2, n: 3 }, X = "<i>x</i>"; let a = -1, b = 1;
    const gam = n => { let g = n % 2 ? Math.sqrt(Math.PI) : 1; for (let z = n % 2 ? 0.5 : 1; z < n / 2 - 1e-9; z++) g *= z; return g; };                 // Γ(n/2)
    const tc = n => gam(n + 1) / Math.sqrt(n * Math.PI) / gam(n);
    const D = [
      { n: "正規分布 N(μ, σ²)", use: ["mu", "sg"], r: [-8, 8], ab: [-1, 1], f: x => phi((x - p.mu) / p.sg) / p.sg, F: x => Phi((x - p.mu) / p.sg), E: () => p.mu, V: () => p.sg ** 2, e: () => `<i>f</i>(${X}) = ${frac("1", "√(2π) <i>σ</i>")} <i>e</i><sup>−(${X} − <i>μ</i>)²/2<i>σ</i>²</sup>`,
        x: () => `<div>標準化すると，<span class="m">${fmt((a - p.mu) / p.sg)} ≦ <i>Z</i> ≦ ${fmt((b - p.mu) / p.sg)}</span></div>` },
      { n: "一様分布(α ≦ x ≦ β)", use: ["al", "be"], r: [-4, 6], ab: [0.5, 1.5], f: x => x >= p.al && x <= p.be ? 1 / (p.be - p.al) : 0, F: x => Math.min(1, Math.max(0, (x - p.al) / (p.be - p.al))), E: () => (p.al + p.be) / 2, V: () => (p.be - p.al) ** 2 / 12, e: () => `<i>f</i>(${X}) = ${frac("1", "<i>β</i> − <i>α</i>")}(<i>α</i> ≦ ${X} ≦ <i>β</i>)，そのほかでは 0`, cut: () => [p.al, p.be] },
      { n: "指数分布(x ≧ 0)", use: ["l"], r: [-1, 7], ab: [0, 1], f: x => x < 0 ? 0 : p.l * Math.exp(-p.l * x), F: x => x < 0 ? 0 : 1 - Math.exp(-p.l * x), E: () => 1 / p.l, V: () => 1 / p.l ** 2, e: () => `<i>f</i>(${X}) = <i>λe</i><sup>−<i>λ</i>${X}</sup>(${X} ≧ 0)，そのほかでは 0`, cut: () => [0] },
      { n: "t分布(自由度 n)", use: ["n"], r: [-6, 6], ab: [-2, 2], f: x => tc(p.n) * (1 + x * x / p.n) ** (-(p.n + 1) / 2), F: x => 0.5 + simpson(D[3].f, 0, x), E: () => p.n > 1 ? 0 : null, V: () => p.n > 2 ? p.n / (p.n - 2) : null, e: () => "左右対称で，自由度 <i>n</i> が大きいほど，標準正規分布(灰色の破線)に近い．", ref: phi }];
    let q = D[0]; const seg = () => { const c = q.cut ? q.cut() : [], E = [q.r[0], ...c.filter(z => z > q.r[0] && z < q.r[1]), q.r[1]], S = []; for (let i = 0; i + 1 < E.length; i++) S.push([E[i] + 1e-9, E[i + 1] - 1e-9]); return S; };
    const up = new Plot(fig, { ratio: 0.5, yl: "f(x)", label: "確率密度関数" }, g => g.clip(() => {
      for (const [l, r] of seg()) { const u = Math.max(l, a), w = Math.min(r, b); if (u < w) { const P = [[u, 0]]; for (let i = 0; i <= 200; i++) { const x = u + (w - u) * i / 200; P.push([x, q.f(x)]); } P.push([w, 0]); g.path(P, { fill: "rgba(20,99,184,.25)", c: "none" }); } }
      if (q.ref) g.fn(q.ref, ...q.r, { c: "#9aa4b0", w: 1.8, dash: [6, 4] }); for (const [l, r] of seg()) g.fn(q.f, l, r, { c: COL.ink, w: 2.5 });
      if (q.cut) for (const c of q.cut()) g.path([[c, q.f(c - 1e-9)], [c, q.f(c + 1e-9)]], { c: COL.ink, w: 1.2, dash: [3, 3] });
      const m = q.E(); if (m !== null) { g.path([[m, 0], [m, 99]], { c: COL.c, w: 1.4, dash: [5, 4] }); g.text("平均", m, g.yr[1], { font: "12px sans-serif", c: COL.c, dy: 10, dx: 4 }); }
      g.dot(a, 0, {}); g.dot(b, 0, {}); g.text("a", a, 0, { c: COL.b, al: "center", dy: -15 }); g.text("b", b, 0, { c: COL.b, al: "center", dy: -15 });
    }));
    const lo = new Plot(fig, { ratio: 0.32, y: [-0.12, 1.15], yl: "F(x)", label: "分布関数" }, g => g.clip(() => {
      const P = []; for (let i = 0; i <= 300; i++) { const x = q.r[0] + (q.r[1] - q.r[0]) * i / 300; P.push([x, q.F(x)]); } g.path(P, { w: 2.5 }); const u = q.F(a), w = q.F(b);
      g.path([[a, u], [q.r[0], u]], { c: COL.b, w: 1, dash: [4, 4] }); g.path([[b, w], [q.r[0], w]], { c: COL.b, w: 1, dash: [4, 4] }); const z = q.r[0] + 0.02 * (q.r[1] - q.r[0]); g.path([[z, u], [z, w]], { c: COL.b, w: 5 }); g.dot(a, u, {}); g.dot(b, w, {});
    }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      up.x = lo.x = q.r; let M = 0; for (let i = 0; i <= 400; i++) M = Math.max(M, q.f(q.r[0] + (q.r[1] - q.r[0]) * i / 400)); const st = [0.5, 1, 2, 4].find(z => z > M * 1.08) || M * 1.1; up.y = [-0.1 * st, st * 1.05];
      const m = q.E(), s = q.V(); res.innerHTML = `<div class="m">${q.e()}</div><div>ぬった部分の面積：<span class="m"><i>P</i>(${fmt(a)} ≦ <i>X</i> ≦ ${fmt(b)}) = <b>${fmt(q.F(b) - q.F(a), 4)}</b></span></div><div class="m"><i>F</i>(<i>b</i>) − <i>F</i>(<i>a</i>) = ${fmt(q.F(b), 4)} − ${fmt(q.F(a), 4)}</div>${q.x ? q.x() : ""}<div>平均 ${m === null ? "なし" : fmt(m)}，分散 ${s === null ? "なし(有限の値にならない)" : fmt(s)}</div>`; up.redraw(); lo.redraw();
    };
    choice(side, "分布", D.map(d => d.n), i => { q = D[i]; [a, b] = q.ab; sync(); upd(); });
    const P = {}, S = (k, l, x, y, s) => { P[k] = slider(side, l, x, y, s, p[k], v => { p[k] = v; if (k === "al" && p.be < v + 0.5) { p.be = v + 0.5; P.be.set(p.be); } if (k === "be" && p.al > v - 0.5) { p.al = v - 0.5; P.al.set(p.al); } upd(); }); };
    S("mu", "平均 <i>μ</i>", -3, 3, 0.5); S("sg", "標準偏差 <i>σ</i>", 0.5, 3, 0.1); S("al", "<i>α</i>", -3, 4, 0.5); S("be", "<i>β</i>", -2.5, 5, 0.5); S("l", "<i>λ</i>", 0.2, 3, 0.1); S("n", "自由度 <i>n</i>", 1, 30, 1);
    const box = el("div"); side.append(box); let A, B; const sync = () => { for (const k in P) P[k].show(q.use.includes(k)); box.textContent = ""; A = slider(box, "左の端 <i>a</i>", q.r[0], q.r[1], 0.01, a, v => { a = v; if (b < a) { b = a; B.set(b); } upd(); }); B = slider(box, "右の端 <i>b</i>", q.r[0], q.r[1], 0.01, b, v => { b = v; if (a > b) { a = b; A.set(a); } upd(); }); };
    sync(); side.append(res); upd();
  },
  qs: [["正規分布で，<i>μ</i> − <i>σ</i> ≦ <i>X</i> ≦ <i>μ</i> + <i>σ</i> となる確率を求めよ．<i>μ</i> や <i>σ</i> を変えると，確率は変わるか．", "約 0.6827 で，<i>μ</i> や <i>σ</i> を変えても変わらない．標準化すると，いつも −1 ≦ <i>Z</i> ≦ 1 になるからである．"],
  ["指数分布で <i>λ</i> = 3 にすると，<i>f</i>(0) = 3 になる．確率が 1 をこえてもよいのか．", "<i>f</i>(<i>x</i>) の値は確率ではない．確率は面積で，グラフの下の面積全体は，いつも 1 である．"],
  ["<i>a</i> と <i>b</i> を同じ値にすると，確率はいくつになるか．", "0 になる．連続型の確率変数では，1つの値をとる確率は 0 なので，<i>P</i>(<i>a</i> ≦ <i>X</i> ≦ <i>b</i>) と <i>P</i>(<i>a</i> &lt; <i>X</i> &lt; <i>b</i>) は等しい．"]]
});
