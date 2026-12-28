SIMS.push({
  short: "ばねの振動", title: "ばねの振動と2階の微分方程式",
  lead: `おもりの位置 <i>x</i> は <span class="m"><i>m</i>${frac("d²<i>x</i>", "d<i>t</i>²")} + <i>c</i>${frac("d<i>x</i>", "d<i>t</i>")} + <i>kx</i> = <i>F</i> cos <i>ωt</i></span> を満たす．<i>c</i> は抵抗の強さ，<i>k</i> はばねの強さ，<i>F</i> は外から加える力の大きさである．はじめの位置は <i>x</i> = 1，はじめの速さは 0 とする．`,
  make(fig, side) {
    const T = 30, H = 0.01, p = { m: 1, c: 0.4, k: 4, F: 0, w: 2 }; let t = 0, xs = [];
    const solve = () => { let y = [1, 0]; xs = [1]; const f = (s, [x, v]) => [v, (p.F * Math.cos(p.w * s) - p.c * v - p.k * x) / p.m]; for (let i = 0; i * H < T; i++) { y = rk4(f, i * H, y, H); xs.push(y[0]); } };
    const at = s => xs[Math.min(xs.length - 1, Math.round(s / H))];
    const top = () => Math.max(1.2, Math.max(...xs.map(Math.abs)) * 1.1);
    const pic = new Plot(fig, { axes: false, ratio: 0.2, x: [0, 10], y: [-1, 1], label: "ばねとおもり" }, q => {
      const c = 6 + 2.6 * at(t) / top(), P = [[0.4, 0]], n = 14; q.path([[0.4, -0.8], [0.4, 0.8]], { c: COL.ink, w: 4 });
      for (let i = 0; i <= n; i++) P.push([0.8 + (c - 1.7) * i / n, i % 2 ? 0.38 : -0.38]); P.push([c - 0.6, 0]);
      q.path([[6, -0.95], [6, 0.95]], { c: COL.axis, w: 1, dash: [4, 4] }); q.path(P, { c: COL.sub, w: 1.8 });
      q.path([[c - 0.6, -0.6], [c + 0.6, -0.6], [c + 0.6, 0.6], [c - 0.6, 0.6]], { c: COL.a, fill: "#cfe1f5", w: 2 }); q.text("m", c, 0, { al: "center" });
    });
    const gr = new Plot(fig, { x: [0, T], ratio: 0.5, xl: "t", yl: "x", label: "位置 x のグラフ" }, q => { q.path(xs.map((x, i) => [i * H, x]), { c: "#a9c3df", w: 1.5 }); q.path(xs.slice(0, Math.round(t / H) + 1).map((x, i) => [i * H, x]), { w: 2.5 }); q.dot(t, at(t)); });
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      solve(); gr.y = [-top(), top()]; const { m, c, k, F, w } = p, D = c * c - 4 * m * k;
      const kind = c === 0 ? "減衰しない振動(単振動)" : D < -1e-9 ? "振動しながら減衰する" : D > 1e-9 ? "振動しないで 0 に近づく(過減衰)" : "振動しなくなる境目(臨界減衰)";
      const root = c === 0 ? `± ${fmt(Math.sqrt(k / m))}<i>i</i>` : eigText({ D: Math.abs(D) < 1e-9 ? 0 : D, re: D > 1e-9 ? [(-c - Math.sqrt(D)) / 2 / m, (-c + Math.sqrt(D)) / 2 / m] : [-c / 2 / m, 0], im: D < -1e-9 ? Math.sqrt(-D) / 2 / m : 0 });
      let s = `<div>特性方程式：<span class="m">${terms([[m, "<i>λ</i>²"], [c, "<i>λ</i>"], [k, ""]])} = 0</span></div><div>解：<span class="m"><i>λ</i> = ${root}</span></div><div><b>${F ? "外力がないときは，" : ""}${kind}</b></div>`;
      if (F) { const z = Math.hypot(k - m * w * w, c * w); s += z < 1e-9 ? "<div>抵抗がなく，外力の速さがばねの固有の速さと同じなので，<b>振幅は限りなく大きくなる(共振)</b></div>" : c ? `<div>十分時間がたったあとの振幅：<b>${fmt(F / z)}</b></div>` : "<div>抵抗がないので，外力がないときの振動も残り続ける</div>"; }
      res.innerHTML = s; gr.redraw(); pic.redraw(); time.set(t);
    };
    side.append(el("div", { class: "key" }, "値を変えて，グラフと特性方程式の解をくらべる．"));
    const P = (k, l, a, b, s) => slider(side, l, a, b, s, p[k], v => { p[k] = v; upd(); });
    P("m", "質量 <i>m</i>", 0.5, 3, 0.5); P("c", "抵抗 <i>c</i>", 0, 6, 0.1); P("k", "ばね <i>k</i>", 1, 9, 0.5); P("F", "外力 <i>F</i>", 0, 2, 0.1); P("w", "外力 <i>ω</i>", 0.5, 4, 0.1);
    const time = slider(side, "時刻 <i>t</i>", 0, T, 0.1, 0, v => { t = v; gr.redraw(); pic.redraw(); });
    const b = el("div", { class: "btns" }); side.append(b); const pl = player(b, d => { t += d; if (t >= T) { t = T; time.set(t); gr.redraw(); pic.redraw(); return false; } time.set(t); gr.redraw(); pic.redraw(); });
    button(b, "はじめにもどす", () => { pl.stop(); t = 0; time.set(0); gr.redraw(); pic.redraw(); }); side.append(res); upd();
  },
  qs: [["<i>m</i> = 1，<i>k</i> = 4，<i>F</i> = 0 のとき，<i>c</i> をいくつにすると振動しなくなるか．", "特性方程式 <i>λ</i>² + <i>cλ</i> + 4 = 0 の判別式 <i>c</i>² − 16 が 0 になる <i>c</i> = 4 が境目である．"],
  ["<i>m</i> = 1，<i>k</i> = 4，<i>c</i> = 0，<i>F</i> = 1 のまま，<i>ω</i> を 1.5 から 2 に近づけるとどうなるか．", "ゆれがだんだん大きくなる．<i>ω</i> = 2 では，外力の cos 2<i>t</i> が右辺を 0 とした方程式の解と同じ形になり，特殊解に <i>t</i> sin 2<i>t</i> が現れるので，振幅が限りなく大きくなる(共振)．"]]
});
