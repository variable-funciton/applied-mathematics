SIMS.push({
  short: "定積分", title: "定積分と長方形の面積の和",
  lead: "区間を <i>n</i> 個に分けて長方形をつくり，符号つきの面積(<i>x</i> 軸より上は正，下は負)を足す．<i>n</i> を大きくすると，和が定積分の値に近づく．下のグラフは，<i>a</i> から <i>x</i> までの定積分 <i>S</i>(<i>x</i>) である．",
  make(fig, side) {
    const PI = Math.PI, F = [
      { n: "x²", e: "<i>x</i>²", f: x => x * x, G: x => x ** 3 / 3, g: `${frac("1", "3")}<i>x</i>³`, r: [-1, 3], y: [-1, 9.5], a: 0, b: 2 },
      { n: "x³ − 3x", e: "<i>x</i>³ − 3<i>x</i>", f: x => x ** 3 - 3 * x, G: x => x ** 4 / 4 - 1.5 * x * x, g: `${frac("1", "4")}<i>x</i>⁴ − ${frac("3", "2")}<i>x</i>²`, r: [-2.2, 2.2], y: [-4.5, 4.5], a: -1, b: 2 },
      { n: "sin x", e: "sin <i>x</i>", f: Math.sin, G: x => -Math.cos(x), g: "−cos <i>x</i>", r: [0, 6.3], y: [-1.4, 1.4], a: 0, b: 3.1 },
      { n: "e^(−x)", e: "<i>e</i><sup>−<i>x</i></sup>", f: x => Math.exp(-x), G: x => -Math.exp(-x), g: "−<i>e</i><sup>−<i>x</i></sup>", r: [-1, 4], y: [-0.4, 2.9], a: 0, b: 2 }];
    let q = F[0], a = 0, b = 2, n = 8, w = 0;
    const pos = [0, 1, 0.5], up = new Plot(fig, { ratio: 0.52, label: "関数と長方形" }, p => p.clip(() => {
      const h = (b - a) / n; if (h > 0) for (let i = 0; i < n; i++) { const x = a + i * h, v = q.f(x + pos[w] * h); p.path([[x, 0], [x, v], [x + h, v], [x + h, 0]], { fill: v >= 0 ? "rgba(20,99,184,.2)" : "rgba(194,65,12,.22)", c: n > 60 ? "none" : v >= 0 ? "#7ba3cf" : "#d99a78", w: 1 }); }
      p.fn(q.f, ...q.r, { c: COL.ink, w: 2.5 }); for (const [s, x] of [["a", a], ["b", b]]) { p.path([[x, -99], [x, 99]], { c: COL.c, w: 1.4, dash: [5, 4] }); p.text(s, x, p.yr[1], { dx: s === "a" ? -10 : 10, dy: 10, al: "center", c: COL.c }); }
    }));
    const lo = new Plot(fig, { ratio: 0.34, yl: "S(x)", label: "a から x までの定積分" }, p => p.clip(() => { p.fn(x => q.G(x) - q.G(a), ...q.r, { c: "#b9c6d4", w: 1.8, dash: [5, 4] }); p.fn(x => q.G(x) - q.G(a), a, b, { w: 3 }); p.dot(b, q.G(b) - q.G(a), {}); }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      up.x = lo.x = q.r; up.y = q.y; let s = 0, ar = 0; const h = (b - a) / n; for (let i = 0; i < n; i++) s += q.f(a + (i + pos[w]) * h) * h; for (let i = 0; i < 4000; i++) ar += Math.abs(q.f(a + (i + 0.5) * (b - a) / 4000)) * (b - a) / 4000;
      let l = 0, u = 0; for (let i = 0; i <= 200; i++) { const v = q.G(q.r[0] + (q.r[1] - q.r[0]) * i / 200) - q.G(a); l = Math.min(l, v); u = Math.max(u, v); } lo.y = [l - 0.1 * (u - l), u + 0.12 * (u - l)];
      const I = q.G(b) - q.G(a), C = x => `( ${q.g.replaceAll("<i>x</i>", `(${num(x)})`)} )`;
      res.innerHTML = `<div>長方形の和：<b>${fmt(s, 4)}</b>(<i>n</i> = ${n})</div><div>定積分の値：<b>${fmt(I, 4)}</b></div><div>差：${fmt(s - I, 4)}</div><div>原始関数の1つは <span class="m">${q.g}</span></div><div>この値が，<i>x</i> = <i>b</i> で ${fmt(q.G(b), 4)}，<i>x</i> = <i>a</i> で ${fmt(q.G(a), 4)} なので，その差が定積分になる．</div>${ar - Math.abs(I) > 1e-3 ? `<div>グラフと <i>x</i> 軸の間の面積(負の部分も正として足す)：${fmt(ar, 4)}</div>` : ""}`; up.redraw(); lo.redraw();
    };
    choice(side, "関数 f(x)", F.map(f => f.n), i => { q = F[i]; init(); upd(); });
    choice(side, "長方形の高さ", ["区間の左の端の値", "区間の右の端の値", "区間のまん中の値"], i => { w = i; upd(); });
    const box = el("div"); side.append(box); let A, B; const init = () => { box.textContent = ""; a = q.a; b = q.b; A = slider(box, "下端 <i>a</i>", q.r[0], q.r[1], 0.1, a, v => { a = v; if (b < a) { b = a; B.set(b); } upd(); }); B = slider(box, "上端 <i>b</i>", q.r[0], q.r[1], 0.1, b, v => { b = v; if (a > b) { a = b; A.set(a); } upd(); }); }; init();
    const N = slider(side, "分ける数 <i>n</i>", 1, 200, 1, n, v => { n = v; upd(); }), bb = el("div", { class: "btns" }); side.append(bb); let z = 0;
    player(bb, d => { z += d; if (z > 0.12) { z = 0; n = n >= 200 ? 1 : Math.min(200, Math.ceil(n * 1.12)); N.set(n); upd(); } return n < 200; }); side.append(res); upd();
  },
  qs: [["<i>x</i>² で 0 から 2 まで積分するとき，左の端の値を使った和は，定積分より大きいか小さいか．", "小さい．0 ≦ <i>x</i> ≦ 2 で <i>x</i>² は増加するので，左の端の値は区間の中でいちばん小さく，長方形がグラフの下に入る．"],
  ["sin <i>x</i> を 0 から 2π(およそ 6.3)まで積分すると，ほぼ 0 になるのはなぜか．", "<i>x</i> 軸より上の部分と下の部分の面積が同じで，符号が反対なので打ち消し合う．図形の面積を求めたいときは，正の部分と負の部分に分けて計算する．"],
  ["下のグラフ <i>S</i>(<i>x</i>) の傾きは，上のグラフの何にあたるか．", "<i>f</i>(<i>x</i>) の値にあたる．<i>f</i>(<i>x</i>) &gt; 0 のところで <i>S</i>(<i>x</i>) は増加し，<i>f</i>(<i>x</i>) &lt; 0 のところで減少する．"]]
});
