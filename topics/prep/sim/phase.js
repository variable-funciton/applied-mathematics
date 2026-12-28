SIMS.push({
  short: "平衡点の分類", title: "連立微分方程式の解の動きと平衡点",
  lead: `<span class="m">${frac("d<i>x</i>", "d<i>t</i>")} = <i>ax</i> + <i>by</i>，${frac("d<i>y</i>", "d<i>t</i>")} = <i>cx</i> + <i>dy</i></span> の解が，<i>xy</i> 平面をどのように動くかを見る．図の中をおすと，その点を通る解の曲線をかき加える．`,
  make(fig, side) {
    const p = { a: -1, b: -1, c: 1, d: -2 }; let st = [], sl = {};
    const start0 = () => { st = []; for (let i = 0; i < 8; i++) st.push([2.4 * Math.cos(i * Math.PI / 4 + 0.3), 2.4 * Math.sin(i * Math.PI / 4 + 0.3)]); };
    const F = (t, [x, y]) => [p.a * x + p.b * y, p.c * x + p.d * y];
    const orbit = (z, s) => { const P = [z], h = 0.02 / Math.max(1, Math.hypot(p.a, p.b, p.c, p.d) / 2); let y = z; for (let i = 0; i < 2500; i++) { y = rk4(F, 0, y, s * h); if (Math.hypot(...y) > 9 || Math.hypot(...y) < 0.004) break; P.push(y); } return P; };
    const pl = new Plot(fig, { x: [-3, 3], y: [-3, 3], ratio: 0.85, equal: true, label: "解の曲線" }, q => q.clip(() => {
      const [x0, x1] = q.xr, [y0, y1] = q.yr, n = 0.6;
      for (let x = Math.ceil(x0 / n) * n; x < x1; x += n) for (let y = Math.ceil(y0 / n) * n; y < y1; y += n) { const [u, v] = F(0, [x, y]), l = Math.hypot(u, v); if (l > 1e-9) q.arrow(x - 0.17 * u / l, y - 0.17 * v / l, x + 0.17 * u / l, y + 0.17 * v / l, { c: "#aab4c0", w: 1.2, head: 6 }); }
      const e = eig2(p.a, p.b, p.c, p.d);
      if (!e.im) new Set(e.re).forEach(l => { const v = eigvec(p.a, p.b, p.c, p.d, l); if (v) q.path([[-9 * v[0], -9 * v[1]], [9 * v[0], 9 * v[1]]], { c: COL.c, w: 1.8, dash: [7, 5] }); });
      for (const z of st) { const f = orbit(z, 1); q.path(orbit(z, -1), { w: 1.8 }); q.path(f, { w: 1.8 }); const [u, v] = F(0, z), l = Math.hypot(u, v); if (l > 1e-9) q.arrow(z[0] - 0.01 * u / l, z[1] - 0.01 * v / l, z[0] + 0.16 * u / l, z[1] + 0.16 * v / l, { head: 11 }); }
      q.dot(0, 0, { c: COL.ink });
    }));
    pl.cv.addEventListener("click", e => { const r = pl.cv.getBoundingClientRect(); st.push(pl.inv(e.clientX - r.left, e.clientY - r.top)); if (st.length > 24) st.shift(); pl.redraw(); }); pl.cv.style.cursor = "crosshair";
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const e = eig2(p.a, p.b, p.c, p.d), [l, m] = e.re; let k, w;
      if (Math.abs(e.det) < 1e-9) { k = "行列式が 0"; w = "原点以外にも平衡点があるので，分類の対象にしない．"; }
      else if (e.im) { k = Math.abs(l) < 1e-9 ? "渦心点" : l < 0 ? "安定渦状点" : "不安定渦状点"; w = Math.abs(l) < 1e-9 ? "固有値の実部が 0 なので，原点のまわりを回り続ける．" : `固有値は虚数で，実部が${l < 0 ? "負" : "正"}なので，回りながら${l < 0 ? "原点に近づく" : "原点から遠ざかる"}．`; }
      else if (l * m < 0) { k = "鞍点"; w = "固有値が正と負なので，近づく向きと遠ざかる向きがある．不安定である．"; }
      else { k = m < 0 ? "安定結節点" : "不安定結節点"; w = `固有値が${e.D === 0 ? "2重解で" : "どちらも"}${m < 0 ? "負なので，原点に近づく" : "正なので，原点から遠ざかる"}．`; }
      res.innerHTML = `<div>固有方程式：<span class="m">${terms([[1, "<i>λ</i>²"], [-e.tr, "<i>λ</i>"], [e.det, ""]])} = 0</span></div><div>固有値：<span class="m"><i>λ</i> = ${eigText(e)}</span></div><div><b>${k}</b></div><div>${w}</div>`; pl.redraw();
    };
    const Q = [["安定渦状点", -1, -2, 2, -1], ["安定結節点", -2, 1, 1, -2], ["鞍点", 1, 1, 1, -1], ["不安定結節点", 2, 1, 1, 2], ["不安定渦状点", 0.5, -2, 2, 0.5], ["渦心点", 0, -1, 2, 0]];
    choice(side, "例を選ぶ", Q.map(q => q[0]), i => { set(Q[i]); }); const set = q => { ["a", "b", "c", "d"].forEach((k, i) => { p[k] = q[i + 1]; sl[k].set(p[k]); }); start0(); upd(); };
    for (const k of ["a", "b", "c", "d"]) sl[k] = slider(side, `<i>${k}</i>`, -3, 3, 0.5, p[k], v => { p[k] = v; upd(); });
    const b = el("div", { class: "btns" }); side.append(b); button(b, "曲線を消す", () => { st = []; pl.redraw(); }); button(b, "はじめの曲線にもどす", () => { start0(); pl.redraw(); });
    side.append(res, el("div", { class: "key" }, "緑の破線は，固有ベクトルの向きの直線(固有値が実数のとき)．")); set(Q[0]);
  },
  qs: [["「渦心点」の例から <i>a</i> を −0.5 にすると，曲線はどう変わるか．", "固有値の和 <i>a</i> + <i>d</i> が負になり，実部が負になるので，回りながら原点に近づく(安定渦状点)．"],
  ["行列式 <i>ad</i> − <i>bc</i> が負のとき，必ず鞍点になるのはなぜか．", "固有値の積が <i>ad</i> − <i>bc</i> なので，負ならば固有値は正と負の実数になる．"]]
});
