SIMS.push({
  short: "平面への正射影", title: "平面への正射影と最短距離",
  lead: "2つのベクトル <b><i>a</i></b>，<b><i>b</i></b> を含む平面の上で，点 Q を動かす．平面の外の点 C に最も近い点が，C から下ろした垂線の足，つまり正射影 <i>P</i><b><i>c</i></b> である．",
  make(fig, side) {
    const M = [[[1, 0, 1], [0, 1, 1]], [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [0, 1, 0]], [[1, 2, 0], [0, 1, 1]]], O = [0, 0, 0]; let [a, b] = M[0], c = [0.5, -0.5, 2], s = 0.8, t = -0.9;
    const G = () => { const A = dot(a, a), B = dot(a, b), C = dot(b, b), d = A * C - B * B, u = dot(a, c), v = dot(b, c), x = (C * u - B * v) / d, y = (A * v - B * u) / d, P = [0, 1, 2].map(i => [0, 1, 2].map(j => (C * a[i] * a[j] - B * (a[i] * b[j] + b[i] * a[j]) + A * b[i] * b[j]) / d)); return { x, y, p: add(mul(a, x), mul(b, y)), P, d }; };
    const sp = new Space(fig, { ratio: 0.8, size: 2.4, label: "平面と点" }, q => {
      const g = G(), u = mul(a, 1 / norm(a)), w0 = add(b, u, -dot(b, u)), w = mul(w0, 1 / norm(w0)), m = 2.3, Q = add(mul(a, s), mul(b, t)); q.poly([[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([x, y]) => add(mul(u, x * m), mul(w, y * m))), [120, 175, 235], { al: 0.28, flat: true, edge: "rgba(20,99,184,.4)" });
      q.arrow3(O, a, { c: COL.a }); q.arrow3(O, b, { c: COL.a }); q.text3("a", a, { c: COL.a, dx: 6, dy: 10, font: "italic bold 16px serif" }); q.text3("b", b, { c: COL.a, dx: 6, dy: 10, font: "italic bold 16px serif" }); q.arrow3(O, c, { c: COL.ink, w: 2.5 }); q.text3("C", c, { dx: 8, dy: -8 });
      if (norm(g.p) > 0.02) q.arrow3(O, g.p, { c: COL.c, w: 3.5 }); q.seg(c, g.p, { c: COL.c, w: 2.5 }); q.dot3(g.p, { c: COL.c }); q.text3("Pc", g.p, { c: COL.c, dx: 8, dy: 12 }); q.seg(c, Q, { c: COL.b, w: 2.5 }); q.seg(Q, g.p, { c: COL.sub, w: 1.4, dash: [4, 4] }); q.dot3(Q, {}); q.text3("Q", Q, { c: COL.b, dx: -16, dy: 10 }); q.dot3(c, { c: COL.ink });
    });
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const g = G(), Q = add(mul(a, s), mul(b, t)), r = add(c, g.p, -1), e = add(c, Q, -1), hit = norm(add(Q, g.p, -1)) < 0.02, V = (n, w = "b") => `<b><i>${n}</i></b>`;
      res.innerHTML = `<div class="m">${V("a")} = ${vecText(a)}，${V("b")} = ${vecText(b)}，${V("c")} = ${vecText(c)}</div><div>CQ = <b>${fmt(norm(e), 3)}</b>，最短距離 |${V("c")} − <i>P</i>${V("c")}| = <b>${fmt(norm(r), 3)}</b></div>${hit ? "<div><b>Q が正射影と重なり，距離が最小になっている．</b></div>" : ""}<div class="m">(${V("c")} − OQ) · ${V("a")} = ${fmt(dot(e, a), 3)}，(${V("c")} − OQ) · ${V("b")} = ${fmt(dot(e, b), 3)}</div><div>どちらも 0 のとき，CQ は平面に垂直である．</div><div class="m"><i>P</i>${V("c")} = ${fmt(g.x, 3)}${V("a")} ${g.y < 0 ? "−" : "+"} ${fmt(Math.abs(g.y), 3)}${V("b")} = ${vecText(g.p, 3)}</div><div class="m"><i>P</i> = ${Number.isInteger(g.d) && g.d !== 1 ? frac("1", g.d) : ""}( ${g.P.map(r => r.map(v => num(Math.round(v * g.d * 1000) / 1000)).join("，")).join(" ; ")} )</div>`; sp.redraw();
    };
    choice(side, "平面(a と b)", M.map(([p, q]) => `a = ${vecText(p)}，b = ${vecText(q)}`), i => { [a, b] = M[i]; upd(); }); const S = slider(side, "<b><i>a</i></b> の係数 <i>s</i>", -2, 2, 0.01, s, v => { s = v; upd(); }), T = slider(side, "<b><i>b</i></b> の係数 <i>t</i>", -2, 2, 0.01, t, v => { t = v; upd(); }), bb = el("div", { class: "btns" }); side.append(bb);
    button(bb, "Q を正射影に重ねる", () => { const g = G(); s = g.x; t = g.y; S.set(s); T.set(t); upd(); }); side.append(el("div", { class: "key" }, "Q の位置は，OQ = sa + tb で表す．")); ["x", "y", "z"].forEach((n, i) => slider(side, `C の <i>${n}</i> 座標`, -2, 2, 0.5, c[i], v => { c = [...c]; c[i] = v; upd(); })); side.append(res); upd();
  },
  qs: [["まず <i>s</i>，<i>t</i> を動かして，CQ をできるだけ短くせよ．そのとき，2つの内積はどうなるか．", "どちらも 0 に近づく．最短のとき，CQ は <b><i>a</i></b>，<b><i>b</i></b> の両方に垂直になる．この2つの式が，最小2乗解の正規方程式である．"],
  ["<i>P</i> を2回かけても，1回かけたときと同じになるのはなぜか．", "<i>P</i><b><i>c</i></b> はすでに平面の上にあるので，もう一度正射影をとっても動かない．したがって <i>P</i>² = <i>P</i> である．"],
  ["C が平面の上にあるとき，<i>P</i><b><i>c</i></b> はどうなるか．", "<i>P</i><b><i>c</i></b> = <b><i>c</i></b> となり，最短距離は 0 になる．平面に垂直なベクトルでは，<i>P</i><b><i>c</i></b> = <b>0</b> になる．"]]
});
