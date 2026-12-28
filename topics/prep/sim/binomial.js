SIMS.push({
  short: "二項分布", title: "二項分布と正規分布",
  lead: "確率 <i>p</i> で起こることを <i>n</i> 回くり返したとき，起こる回数 <i>X</i> は二項分布 <span class='m'><i>B</i>(<i>n</i>, <i>p</i>)</span> に従う．<i>n</i> を大きくすると，平均 <i>np</i>，分散 <i>np</i>(1 − <i>p</i>) の正規分布(曲線)に近づく．",
  make(fig, side) {
    let n = 10, p = 0.5, a = 4, b = 6, zoom = true, P = [];
    const pl = new Plot(fig, { ratio: 0.62, yl: "確率", xl: "k", label: "二項分布の棒グラフ" }, g => g.clip(() => {
      const m = n * p, s = Math.sqrt(n * p * (1 - p)); P.forEach((v, k) => { const h = k >= a && k <= b; g.path([[k - 0.5, 0], [k - 0.5, v], [k + 0.5, v], [k + 0.5, 0]], { fill: h ? "rgba(20,99,184,.45)" : "rgba(120,135,150,.2)", c: n > 70 ? "none" : h ? COL.a : "#9aa4b0", w: 1 }); });
      g.fn(x => phi((x - m) / s) / s, ...g.xr, { c: COL.b, w: 2.2 });
    }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const q = 1 - p, m = n * p, s = Math.sqrt(m * q); P = []; let l = n * Math.log(q); for (let k = 0; k <= n; k++) { P.push(Math.exp(l)); l += Math.log((n - k) / (k + 1)) + Math.log(p / q); }
      pl.x = zoom ? [Math.max(-0.8, m - 4.5 * s - 1), Math.min(n + 0.8, m + 4.5 * s + 1)] : [-0.8, n + 0.8]; pl.xt = pl.x[1] - pl.x[0] < 9 ? 1 : 0; const t = Math.max(...P, phi(0) / s) * 1.15; pl.y = [-0.04 * t, t];
      let e = 0; for (let k = a; k <= b; k++) e += P[k]; const u = (a - 0.5 - m) / s, w = (b + 0.5 - m) / s, z = Phi(w) - Phi(u);
      res.innerHTML = `<div>平均 <span class="m"><i>np</i> = ${fmt(m)}</span>，標準偏差 <span class="m">√(<i>np</i>(1 − <i>p</i>)) = ${fmt(s)}</span></div><div>二項分布：<span class="m"><i>P</i>(${a} ≦ <i>X</i> ≦ ${b}) = <b>${fmt(e, 4)}</b></span></div><div>正規分布で近似(半整数補正)：<span class="m"><i>P</i>(${fmt(u)} ≦ <i>Z</i> ≦ ${fmt(w)}) ≒ <b>${fmt(z, 4)}</b></span></div><div>差：${fmt(z - e, 4)}</div>`; pl.redraw();
    };
    const box = el("div"); let A, B; const sync = () => { a = Math.min(a, n); b = Math.min(b, n); box.textContent = ""; A = slider(box, "<i>a</i>", 0, n, 1, a, v => { a = v; if (b < a) { b = a; B.set(b); } upd(); }); B = slider(box, "<i>b</i>", 0, n, 1, b, v => { b = v; if (a > b) { a = b; A.set(a); } upd(); }); };
    const N = slider(side, "回数 <i>n</i>", 1, 200, 1, n, v => { n = v; sync(); upd(); }); slider(side, "確率 <i>p</i>", 0.05, 0.95, 0.05, p, v => { p = v; upd(); }); side.append(box); sync();
    check(side, "平均の近くを拡大する", true, v => { zoom = v; upd(); }); const bb = el("div", { class: "btns" }); side.append(bb); let z = 0;
    player(bb, d => { z += d; if (z > 0.15) { z = 0; n = n >= 200 ? 1 : Math.min(200, Math.ceil(n * 1.08)); N.set(n); sync(); upd(); } return n < 200; }); side.append(res, el("div", { class: "key" }, "棒の幅は 1 なので，棒の面積がその回数の確率になる．濃い棒が a 回から b 回まで．半整数補正は，a − 0.5 から b + 0.5 までの面積で近似すること．")); upd();
  },
  qs: [["<i>n</i> = 10，<i>p</i> = 0.5 で，ちょうど5回起こる確率はいくつか．", "<i>a</i> = <i>b</i> = 5 とすると，約 0.2461 である．いちばん起こりやすい回数でも，約4回に1回しか起こらない．"],
  ["<i>p</i> = 0.05 のとき，<i>n</i> = 10 と <i>n</i> = 200 で，正規分布との合い方をくらべよ．", "<i>n</i> = 10 では左にかたよっていて合わないが，<i>n</i> = 200 ではだいぶ近づく．<i>np</i> と <i>n</i>(1 − <i>p</i>) がどちらも大きいときに(5 以上が目安)，よく合う．"]]
});
