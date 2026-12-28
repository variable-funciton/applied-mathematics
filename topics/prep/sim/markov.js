SIMS.push({
  short: "確率の漸化式", title: "3つの部屋を動く点と確率の漸化式",
  lead: "部屋 A，B，C がこの順にならんでいる．1回ごとに，A と C からは確率 <i>s</i> で B に移り，B からは A と C にそれぞれ確率 <i>t</i> で移る(そのほかはとどまる)．たくさんの点を動かして，漸化式で求めた確率とくらべる．",
  make(fig, side) {
    let s = 0.4, t = 0.2, K = 300, n = 0, st = 0, S = [], H = [], Q = [], mv = 1; const step = ([a, b, c]) => [a * (1 - s) + b * t, (a + c) * s + b * (1 - 2 * t), b * t + c * (1 - s)];
    const cnt = () => { const c = [0, 0, 0]; S.forEach(z => c[z.r]++); return c.map(v => v / K); }, spot = r => [r * 3.3 + 0.35 + Math.random() * 2.3, 0.25 + Math.random() * 1.9];
    const reset = () => { n = 0; mv = 1; S = Array.from({ length: K }, () => { const p = spot(st); return { r: st, p, o: p }; }); H = [cnt()]; Q = [[0, 0, 0].map((_, i) => i === st ? 1 : 0)]; for (let i = 0; i < 30; i++) Q.push(step(Q[i])); };
    const go = () => { S.forEach(z => { const u = Math.random(); let r = z.r; if (r === 1) r = u < t ? 0 : u < 2 * t ? 2 : 1; else if (u < s) r = 1; z.o = z.p; if (r !== z.r) z.p = spot(r); z.r = r; }); n++; mv = 0; H.push(cnt()); };
    const rm = new Plot(fig, { axes: false, ratio: 0.27, x: [-0.2, 9.8], y: [-0.1, 2.6], label: "3つの部屋と点" }, g => {
      [0, 1, 2].forEach(i => { const x = i * 3.3; g.path([[x, 0], [x + 3, 0], [x + 3, 2.4], [x, 2.4]], { fill: "#f3f6fa", c: COL.axis, w: 1.6 }); g.text("ABC"[i], x + 0.12, 2.15, { font: "bold 15px sans-serif" }); if (i) g.path([[x - 0.32, 1.2], [x + 0.02, 1.2]], { c: COL.axis, w: 9 }); });
      const k = mv < 1 ? mv * mv * (3 - 2 * mv) : 1; g.g.fillStyle = COL.a; S.forEach(z => { g.g.beginPath(); g.g.arc(g.X(z.o[0] + (z.p[0] - z.o[0]) * k), g.Y(z.o[1] + (z.p[1] - z.o[1]) * k), K > 600 ? 1.6 : 2.6, 0, 7); g.g.fill(); });
    });
    const C = [COL.a, COL.b, COL.c], gr = new Plot(fig, { x: [0, 30], y: [0, 1.05], ratio: 0.5, xl: "n", yl: "確率", label: "確率の変化" }, g => g.clip(() => { [0, 1, 2].forEach(j => { g.path(Q.map((q, i) => [i, q[j]]), { c: C[j], w: 2, dash: [[], [8, 4], [3, 3]][j] }); H.forEach((h, i) => g.dot(i, h[j], { c: C[j], r: 3.6 })); }); }));
    fig.append(el("div", { class: "key" }, "線：漸化式で求めた確率(青の実線 A，赤の破線 B，緑の点線 C)　丸：点の割合"));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const h = H[H.length - 1], q = Q[n], w = 2 * t + s, r = 1 - s - 2 * t, L = [t / w, s / w, t / w], q0 = st === 1 ? 1 : 0;
      res.innerHTML = `<div><i>n</i> = ${n} 回目</div><div>漸化式の確率：A ${fmt(q[0], 3)}，B ${fmt(q[1], 3)}，C ${fmt(q[2], 3)}</div><div>点の割合：　　A ${fmt(h[0], 3)}，B ${fmt(h[1], 3)}，C ${fmt(h[2], 3)}</div><div>B にいる確率 <i>q<sub>n</sub></i> の漸化式：<span class="m"><i>q</i><sub><i>n</i>+1</sub> = ${terms([[+r.toFixed(4), "<i>q<sub>n</sub></i>"], [s, ""]])}</span></div><div class="m"><i>q<sub>n</sub></i> = ${fmt(L[1], 3)} ${q0 - L[1] < 0 ? "−" : "+"} ${fmt(Math.abs(q0 - L[1]), 3)} × (${num(r)})<sup><i>n</i></sup></div><div>極限：<b>A ${fmt(L[0], 3)}，B ${fmt(L[1], 3)}，C ${fmt(L[2], 3)}</b></div>`; rm.redraw(); gr.redraw();
    };
    slider(side, "A，C → B の <i>s</i>", 0.1, 0.9, 0.05, s, v => { s = v; reset(); upd(); }); slider(side, "B → A，C の <i>t</i>", 0.05, 0.5, 0.05, t, v => { t = v; reset(); upd(); }); choice(side, "はじめの部屋", ["A", "B", "C"], i => { st = i; reset(); upd(); }); choice(side, "点の個数", ["300", "30", "3000"], i => { K = [300, 30, 3000][i]; reset(); upd(); });
    const b = el("div", { class: "btns" }); side.append(b); let z = 1; const pl = player(b, d => { if (mv < 1) { mv = Math.min(1, mv + d * 2.5); rm.redraw(); return; } if (n >= 30) return false; go(); upd(); });
    button(b, "1回進める", () => { pl.stop(); if (n < 30) { go(); mv = 1; upd(); } }); button(b, "はじめから", () => { pl.stop(); reset(); upd(); }); side.append(res); reset(); upd();
  },
  qs: [["はじめの部屋を変えると，極限は変わるか．", "変わらない．はじめの部屋によってちがう部分は (1 − <i>s</i> − 2<i>t</i>)<sup><i>n</i></sup> などの項で，公比の絶対値が 1 より小さいので 0 に近づく．"],
  ["極限の確率を，漸化式を解かずに求める方法はあるか．", "次の回も同じ確率になる値を求める．B から A に移る割合 <i>tq</i> と，A から B に移る割合 <i>sp</i> が等しくなるので，<i>p</i> : <i>q</i> = <i>t</i> : <i>s</i> である．答案では，極限があることを漸化式から示す必要がある．"],
  ["点の個数を 30 にすると，丸が線からずれるのはなぜか．", "1つ1つの点は偶然で動くので，個数が少ないと割合のばらつきが大きい．個数を増やすと，確率に近づく(大数の法則)．"]]
});
