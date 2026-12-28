SIMS.push({
  short: "漸化式と極限", title: "漸化式で定めた数列の収束",
  lead: "<span class='m'><i>a</i><sub><i>n</i>+1</sub> = <i>f</i>(<i>a<sub>n</sub></i>)</span> で定まる数列を，<i>y</i> = <i>f</i>(<i>x</i>) と <i>y</i> = <i>x</i> のグラフの間を行き来する折れ線で追う．2つのグラフの交点が，極限の候補である．",
  make(fig, side) {
    const x = "<i>a<sub>n</sub></i>", F = [
      { n: "aₙ₊₁ = √(aₙ + k)", f: (x, k) => Math.sqrt(Math.max(0, x + k)), k: [1, 12, 0.5, 3], a: [0, 6, 0.1, 0.5], L: k => (1 + Math.sqrt(1 + 4 * k)) / 2, d: (l) => 1 / 2 / l, e: `√(${x} + <i>k</i>)`, r: [0, 6.5], q: "<i>α</i> = √(<i>α</i> + <i>k</i>)" },
      { n: "aₙ₊₁ = (aₙ + k/aₙ)/2", f: (x, k) => (x + k / x) / 2, k: [1, 12, 0.5, 5], a: [0.5, 6, 0.1, 6], L: k => Math.sqrt(k), d: () => 0, e: `${frac("1", "2")}( ${x} + ${frac("<i>k</i>", x)} )`, r: [0, 6.5], q: `<i>α</i> = ${frac("1", "2")}( <i>α</i> + ${frac("<i>k</i>", "<i>α</i>")} )` },
      { n: "aₙ₊₁ = k aₙ + 1", f: (x, k) => k * x + 1, k: [-1.2, 1.2, 0.1, 0.6], a: [-4, 6, 0.1, -3], L: k => Math.abs(k - 1) < 1e-9 ? null : 1 / (1 - k), d: (l, k) => k, e: `<i>k</i>${x} + 1`, r: [-6, 8], q: "<i>α</i> = <i>kα</i> + 1" }];
    let q = F[0], k = 3, a = 0.5, n = 1, A = [], K, S; const calc = () => { A = [a]; for (let i = 0; i < 40; i++) A.push(q.f(A[i], k)); };
    const w = new Plot(fig, { ratio: 0.78, equal: true, label: "くもの巣図" }, g => g.clip(() => {
      g.path([[-99, -99], [99, 99]], { c: COL.sub, w: 1.5, dash: [6, 4] }); g.fn(x => q.f(x, k), q === F[1] ? 0.02 : q === F[0] ? Math.max(-k, g.xr[0]) : g.xr[0], g.xr[1], { c: COL.ink, w: 2.5 }); const P = [[A[0], 0]]; for (let i = 0; i < n; i++) P.push([A[i], A[i + 1]], [A[i + 1], A[i + 1]]); g.path(P, { c: COL.b, w: 2 }); g.dot(A[0], 0, {}); const e = P[P.length - 1]; g.dot(...e, { r: 5 }); const l = q.L(k); if (l !== null) g.dot(l, l, { c: COL.c, r: 5 }); g.text("y = f(x)", ...(q === F[2] ? [5, q.f(5, k)] : [5.2, q.f(5.2, k)]), { dy: q === F[2] ? -14 : 16, al: "center", font: "italic 13px serif" }); g.text("y = x", ...(q === F[2] ? [-4.2, -4.2] : [1, 1]), { dx: 8, dy: 10, c: COL.sub, font: "italic 13px serif" });
    }));
    const sq = new Plot(fig, { x: [0.5, 20.5], ratio: 0.32, xl: "n", yl: "aₙ", xt: 1, label: "数列の値" }, g => g.clip(() => { const l = q.L(k); if (l !== null) g.path([[0, l], [99, l]], { c: COL.c, w: 1.5, dash: [6, 4] }); for (let i = 0; i <= Math.min(n, 19); i++) g.dot(i + 1, A[i], { r: 4 }); }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      calc(); w.x = w.y = q.r; sq.y = q.r; const l = q.L(k), B = A.slice(0, 12), dn = B.slice(1).map((v, i) => v - B[i]), eps = 1e-12, up = dn.every(v => v >= -eps), down = dn.every(v => v <= eps), d1 = dn.slice(1), dl = l === null ? 1 : q.d(l, k), conv = l !== null && (Math.abs(dl) < 1 || dn.every(v => Math.abs(v) < eps));
      const kind = dn.every(v => Math.abs(v) < 1e-9) ? "はじめから一定である．" : up ? "単調に増加する．" : down ? "単調に減少する．" : d1.every(v => v <= eps) ? "第2項からは単調に減少する．" : d1.every(v => v >= -eps) ? "第2項からは単調に増加する．" : "増減をくり返す．";
      res.innerHTML = `<div class="m"><i>a</i><sub><i>n</i>+1</sub> = ${q.e}</div><div class="m"><i>a</i><sub>1</sub> = ${num(a)}，<i>a</i><sub>${n + 1}</sub> = <b>${fmt(A[n], 6)}</b></div><div>${kind}</div><div>極限の候補：<span class="m">${q.q}</span> より ${l === null ? "解なし" : `<b><i>α</i> = ${fmt(l, 6)}</b>`}</div><div>交点での <i>f</i> ′ の値は ${fmt(dl)}．${conv ? "<b>収束する．</b>" : "<b>収束しない．</b>"}</div>`; w.redraw(); sq.redraw(); N.set(n);
    };
    choice(side, "漸化式", F.map(f => f.n), i => { q = F[i]; mk(); upd(); }); const box = el("div"); side.append(box); const mk = () => { box.textContent = ""; k = q.k[3]; a = q.a[3]; n = 1; K = slider(box, "<i>k</i>", ...q.k, v => { k = v; upd(); }); S = slider(box, "はじめの値 <i>a</i><sub>1</sub>", ...q.a, v => { a = v; upd(); }); }; mk();
    const N = slider(side, "進める回数", 1, 19, 1, 1, v => { n = v; upd(); }), b = el("div", { class: "btns" }); side.append(b); let z = 0; player(b, d => { z += d; if (z > 0.5) { z = 0; n = n >= 19 ? 1 : n + 1; upd(); } return n < 19; }); side.append(res); upd();
  },
  qs: [["<i>a<sub>n</sub></i><sub>+1</sub> = √(<i>a<sub>n</sub></i> + <i>k</i>) で，<i>a</i><sub>1</sub> が極限 <i>α</i> より小さいとき，増加するか減少するか．", "増加する．<i>α</i> より左では <i>y</i> = <i>f</i>(<i>x</i>) が <i>y</i> = <i>x</i> より上にあるので，<i>a</i><sub><i>n</i>+1</sub> &gt; <i>a<sub>n</sub></i> となる．しかも <i>α</i> をこえない．答案では，「単調に増加し，上に有界なので収束する」と書く．"],
  ["方程式 <i>α</i> = <i>f</i>(<i>α</i>) が解ければ，収束するといえるか．", "いえない．例えば <i>a<sub>n</sub></i><sub>+1</sub> = <i>k a<sub>n</sub></i> + 1 で <i>k</i> = −1.2 とすると，<i>α</i> はあるが，数列は離れていく．先に収束することを示してから，<i>α</i> を求める．"]]
});
