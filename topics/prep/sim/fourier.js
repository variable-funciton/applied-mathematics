SIMS.push({
  short: "フーリエ級数", title: "フーリエ級数の部分和",
  lead: "周期 2π の関数を，sin や cos の和で近づける．足す項の数を増やすと，もとの関数(灰色)に近づいていく．",
  make(fig, side) {
    const PI = Math.PI, W = x => x - 2 * PI * Math.floor((x + PI) / (2 * PI)), od = k => 2 * k - 1, S = "<i>x</i>";
    const F = [
      { n: "方形波(−π < x < 0 で −1，0 < x < π で 1)", f: x => Math.sign(W(x)), t: (k, x) => 4 / PI * Math.sin(od(k) * x) / od(k), a0: 0, y: [-1.6, 1.6], jump: true, e: `${frac("4", "π")}( sin ${S} + ${frac("1", "3")} sin 3${S} + ${frac("1", "5")} sin 5${S} + … )`, m: k => od(k), pt: 1 },
      { n: "のこぎり波(−π < x < π で x)", f: x => W(x), t: (k, x) => 2 * (k % 2 ? 1 : -1) * Math.sin(k * x) / k, a0: 0, y: [-4.4, 4.4], jump: true, e: `2( sin ${S} − ${frac("1", "2")} sin 2${S} + ${frac("1", "3")} sin 3${S} − … )`, m: k => k, pt: PI },
      { n: "三角波(−π ≦ x ≦ π で |x|)", f: x => Math.abs(W(x)), t: (k, x) => -4 / PI * Math.cos(od(k) * x) / od(k) ** 2, a0: PI / 2, y: [-1.8, 4], jump: false, e: `${frac("π", "2")} − ${frac("4", "π")}( cos ${S} + ${frac("1", "3²")} cos 3${S} + ${frac("1", "5²")} cos 5${S} + … )`, m: k => od(k), pt: PI }];
    let q = F[0], n = 3, each = true; const sum = x => { let s = q.a0; for (let k = 1; k <= n; k++) s += q.t(k, x); return s; };
    const pl = new Plot(fig, { x: [-1.5 * PI, 1.5 * PI], ratio: 0.62, xt: PI / 2, xn: i => i % 2 ? "" : i === 0 ? "0" : (i < 0 ? "−" : "") + (Math.abs(i) === 2 ? "" : Math.abs(i) / 2) + "π", label: "関数と部分和" }, p => p.clip(() => {
      if (each) for (let k = Math.max(1, n - 4); k <= n; k++) p.fn(x => q.t(k, x), -1.5 * PI, 1.5 * PI, { c: "#9ccaa9", w: 1.2 });
      const cut = q.jump ? (q === F[0] ? [-1, 0, 1] : [-1, 1]).map(i => i * PI) : [], E = [-1.5 * PI, ...cut, 1.5 * PI]; for (let i = 0; i + 1 < E.length; i++) p.fn(q.f, E[i] + 1e-6, E[i + 1] - 1e-6, { c: "#9aa4b0", w: 4 });
      p.path(Array.from({ length: 2401 }, (_, i) => { const x = -1.5 * PI + 3 * PI * i / 2400; return [x, sum(x)]; }), { w: 2 });
    }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      pl.y = q.y; let M = -9, E = 0; const N = 4000; for (let i = 0; i < N; i++) { const x = -PI + 2 * PI * (i + 0.5) / N, s = sum(x); M = Math.max(M, s); E += (s - q.f(x)) ** 2 * 2 * PI / N; }
      res.innerHTML = `<div class="m">${q.e}</div><div>足した項の数：<b>${n}</b>(最後の項は ${q === F[2] ? "cos" : "sin"} ${q.m(n) === 1 ? "" : q.m(n)}<i>x</i>)</div><div>部分和の最大値：<b>${fmt(M, 3)}</b>(もとの関数は ${q === F[0] ? "1" : "π ≒ 3.142"})</div><div>差の2乗の積分(1周期分)：${fmt(E, 3)}</div>`; pl.redraw();
    };
    choice(side, "関数", F.map(g => g.n), i => { q = F[i]; upd(); });
    const s = slider(side, "項の数", 1, 60, 1, n, v => { n = v; upd(); }); check(side, "最後の5項を，1つずつ細い線でかく", true, v => { each = v; pl.redraw(); });
    const b = el("div", { class: "btns" }); side.append(b); let z = 0; player(b, d => { z += d; if (z > 0.25) { z = 0; n = n >= 60 ? 1 : n + 1; s.set(n); upd(); } return n < 60; }); side.append(res); upd();
  },
  qs: [["方形波で項の数を増やしても，とぶところの近くの出っぱりは小さくなるか．", "幅はせまくなるが，高さはほとんど変わらない．最大値は約 1.179 に近づき，とびの大きさ 2 の約 9 % だけはみ出す(ギブス現象)．"],
  ["三角波は，少ない項の数でもよく合う．なぜか．", "係数が 1/<i>n</i>² の速さで小さくなるからである．連続でない方形波やのこぎり波では，1/<i>n</i> の速さでしか小さくならない．"]]
});
