SIMS.push({
  short: "三角関数のグラフ", title: "三角関数のグラフと単位円",
  lead: `<span class="m"><i>y</i> = <i>A</i> sin <i>k</i>(<i>x</i> − <i>α</i>) + <i>d</i></span> のグラフを見る．円は，角 <span class="m"><i>θ</i> = <i>k</i>(<i>x</i> − <i>α</i>)</span> を表す単位円である．<i>x</i> を動かすと，円の上の点とグラフの上の点がいっしょに動く．`,
  make(fig, side) {
    const PI = Math.PI, p = { A: 1, k: 1, al: 0, d: 0 }, N = ["sin", "cos", "tan"]; let m = 0, x = PI / 6;
    const th = u => p.k * (u - p.al * PI / 12), f = u => p.A * Math[N[m]](th(u)) + p.d, box = el("div", { class: "two" }); fig.append(box);
    const cir = new Plot(box, { axes: false, ratio: 1.05, x: [-1.35, 1.5], y: [-1.4, 1.4], equal: true, label: "単位円" }, q => q.clip(() => {
      const t = th(x), c = Math.cos(t), s = Math.sin(t), P = []; for (let i = 0; i <= 120; i++) P.push([Math.cos(i * PI / 60), Math.sin(i * PI / 60)]);
      q.arrow(-1.3, 0, 1.4, 0, { c: COL.axis, w: 1, head: 8 }); q.arrow(0, -1.35, 0, 1.35, { c: COL.axis, w: 1, head: 8 }); q.path(P, { c: COL.sub, w: 1.6 });
      const r = [], T = ((t % (2 * PI)) + 2 * PI) % (2 * PI); for (let i = 0; i <= 60; i++) r.push([0.26 * Math.cos(T * i / 60), 0.26 * Math.sin(T * i / 60)]); q.path(r, { c: COL.c, w: 2 }); q.text("θ", 0.38 * Math.cos(T / 2), 0.38 * Math.sin(T / 2), { c: COL.c, al: "center" });
      if (m === 2) { q.path([[1, -3], [1, 3]], { c: COL.axis, w: 1, dash: [4, 4] }); if (Math.abs(c) > 0.02) { q.path([[0, 0], [1, s / c]], { c: COL.sub, w: 1.2, dash: [5, 4] }); q.path([[1, 0], [1, s / c]], { c: COL.b, w: 5 }); } }
      q.path([[0, 0], [c, s]], { c: COL.a, w: 2.5 }); if (m === 0) { q.path([[c, 0], [c, s]], { c: COL.b, w: 5 }); q.path([[0, 0], [c, 0]], { c: COL.sub, w: 1 }); } if (m === 1) { q.path([[0, 0], [c, 0]], { c: COL.b, w: 5 }); q.path([[c, 0], [c, s]], { c: COL.sub, w: 1, dash: [4, 4] }); }
      q.dot(c, s, { c: COL.a });
    }));
    const gr = new Plot(box, { x: [-PI, 3 * PI], y: [-4, 4], ratio: 0.5, xt: PI / 2, xn: i => i % 2 ? "" : i === 0 ? "0" : (i < 0 ? "−" : "") + (Math.abs(i) === 2 ? "" : Math.abs(i) / 2) + "π", label: "グラフ" }, q => q.clip(() => {
      const draw = (g, k, a, o) => { if (m < 2) return q.fn(g, -PI, 3 * PI, o); const n0 = Math.floor((k * (-PI - a) - PI / 2) / PI), n1 = Math.ceil((k * (3 * PI - a) + PI / 2) / PI); for (let n = n0; n <= n1; n++) { const l = a + (n * PI - PI / 2) / k, r = a + (n * PI + PI / 2) / k; if (o.asy) q.path([[r, -9], [r, 9]], { c: COL.axis, w: 1, dash: [5, 4] }); q.fn(g, l + 0.02 / k, r - 0.02 / k, o); } };
      draw(Math[N[m]], 1, 0, { c: "#aeb7c2", w: 2, dash: [6, 4] }); if (p.d) q.path([[-9, p.d], [30, p.d]], { c: COL.c, w: 1.2, dash: [3, 3] });
      draw(f, p.k, p.al * PI / 12, { w: 2.5, asy: true });
      if (m < 2 || Math.abs(Math.cos(th(x))) > 0.02) { q.path([[x, p.d], [x, f(x)]], { c: COL.b, w: 3 }); q.dot(x, f(x), {}); }
    }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const { A, k, al, d } = p, a12 = Math.abs(al), inn = al ? `( <i>x</i> ${al > 0 ? "−" : "+"} ${piText(a12)} )` : "<i>x</i>", per = (m === 2 ? 1 : 2) / k, c = Math.cos(th(x));
      const eq = `<i>y</i> = ${A === 0 ? "" : (A < 0 ? "−" : "") + (Math.abs(A) === 1 ? "" : num(Math.abs(A))) + ` ${N[m]} ${k === 1 ? "" : num(k)}${inn}`}${d ? (d > 0 ? (A === 0 ? "" : " + ") : A === 0 ? "−" : " − ") + num(Math.abs(d)) : A === 0 ? "0" : ""}`;
      const mv = [al ? `<i>x</i> 軸方向に ${piText(al)}` : "", d ? `<i>y</i> 軸方向に ${num(d)}` : ""].filter(Boolean).join("，");
      res.innerHTML = `<div class="m"><b>${eq}</b></div><div>周期：<span class="m">${Number.isInteger(per * 12) ? piText(per * 12) : num(per) + "π"}</span>${A === 0 ? "(<i>A</i> = 0 のときは定数)" : ""}</div>` + (m < 2 ? `<div>値の範囲：<span class="m">${num(d - Math.abs(A))} ≦ <i>y</i> ≦ ${num(d + Math.abs(A))}</span></div>` : "<div>値の範囲：すべての実数(<i>A</i> ≠ 0 のとき)．灰色のたての破線は漸近線である．</div>") +
        (mv ? `<div>${mv} だけ平行移動している．</div>` : "") + `<div class="m"><i>x</i> = ${fmt(x)}，<i>θ</i> = ${fmt(th(x) * 180 / PI, 0)}°，<i>y</i> = ${m === 2 && Math.abs(c) < 0.02 ? "(値がない，または非常に大きい)" : fmt(f(x))}</div>`; cir.redraw(); gr.redraw();
    };
    choice(side, "関数", ["sin", "cos", "tan"], i => { m = i; upd(); });
    const P = (k, l, a, b, s) => slider(side, l, a, b, s, p[k], v => { p[k] = v; upd(); });
    P("A", "<i>A</i>", -3, 3, 0.5); P("k", "<i>k</i>", 0.5, 4, 0.5); P("al", "<i>α</i>(×π/12)", -12, 12, 1); P("d", "<i>d</i>", -1, 1, 0.5);
    const s = slider(side, "<i>x</i>", -3.14, 9.42, 0.01, 0.52, v => { x = v; upd(); }), b = el("div", { class: "btns" }); side.append(b);
    player(b, d => { x += d * 1.2; if (x > 9.42) x = -3.14; s.set(x); upd(); }); side.append(res, el("div", { class: "key" }, "灰色の破線は，もとの y = sin x(cos x，tan x)．赤い線の長さが，円とグラフで対応する(A = 1，d = 0 のとき同じ長さ)．")); upd();
  },
  qs: [["<i>k</i> を 2 にすると，周期は何倍になるか．", `${frac("1", "2")} 倍になる．角が2倍の速さで進むので，半分の <i>x</i> で1周する．`],
  [`<span class="m"><i>y</i> = sin <i>x</i></span> のグラフを平行移動して，<span class="m"><i>y</i> = cos <i>x</i></span> のグラフに重ねよ．`, `<i>x</i> 軸方向に −${frac("π", "2")} だけ平行移動する(<i>α</i> の目盛りを −6 にする)．sin(<i>x</i> + ${frac("π", "2")}) = cos <i>x</i> である．`],
  [`<span class="m"><i>y</i> = sin(2<i>x</i> − ${frac("π", "3")})</span> は，<span class="m"><i>y</i> = sin 2<i>x</i></span> を <i>x</i> 軸方向にどれだけ平行移動したものか．`, `2<i>x</i> − ${frac("π", "3")} = 2( <i>x</i> − ${frac("π", "6")} ) なので，${frac("π", "6")} である．${frac("π", "3")} ではない．`]]
});
