SIMS.push({
  short: "グラム・シュミット", title: "グラム・シュミットの直交化",
  lead: "1次独立な3つのベクトルから，互いに垂直で大きさが 1 のベクトルをつくる．手順を1つずつ進めて，何を引いているのかを見る．図は指やマウスで回せる．",
  make(fig, side) {
    const Q = [[[1, 1, 0], [1, 0, 1], [0, 1, 1]], [[2, 0, 0], [1, 2, 0], [1, 1, 2]], [[1, 1, 1], [0, 1, 1], [0, 0, 1]], [[1, -1, 0], [1, 1, 1], [0, 1, 2]]]; let A = Q[0], k = 0;
    const s3 = ["もとのベクトル", "<b><i>a</i></b><sub>1</sub> を大きさでわって <b><i>u</i></b><sub>1</sub> にする", "<b><i>a</i></b><sub>2</sub> から，<b><i>u</i></b><sub>1</sub> の向きの成分(正射影)を引く", "残りを大きさでわって <b><i>u</i></b><sub>2</sub> にする", "<b><i>a</i></b><sub>3</sub> の，<b><i>u</i></b><sub>1</sub> と <b><i>u</i></b><sub>2</sub> の平面への正射影を求める", "<b><i>a</i></b><sub>3</sub> から正射影を引く(平面に垂直になる)", "残りを大きさでわって <b><i>u</i></b><sub>3</sub> にする"];
    const G = () => { const [a, b, c] = A, u = mul(a, 1 / norm(a)), p = mul(u, dot(b, u)), v = add(b, p, -1), w = mul(v, 1 / norm(v)), q = add(mul(u, dot(c, u)), mul(w, dot(c, w))), r = add(c, q, -1), z = mul(r, 1 / norm(r)); return { a, b, c, u, p, v, w, q, r, z }; }, O = [0, 0, 0];
    const sp = new Space(fig, { ratio: 0.8, size: 2.2, label: "3つのベクトル" }, s => {
      const g = G(), V = (v, t, c, o = {}) => { s.arrow3(O, v, { c, ...o }); s.text3(t, v, { c, dx: 7, dy: -7, font: "italic bold 16px serif" }); }, D = (a, b, c = COL.sub) => s.seg(a, b, { c, w: 1.6, dash: [5, 4], up: 0.03 }), old = "#a5afba";
      const right = (o, a, b) => { const x = add(o, a, 0.16), y = add(x, b, 0.16), z = add(o, b, 0.16); s.line([x, y, z], { c: COL.sub, w: 1.4, up: 0.05 }); };
      if (k >= 4) { const m = 1.7; s.poly([[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([x, y]) => add(mul(g.u, x * m), mul(g.w, y * m))), [120, 175, 235], { al: 0.22, flat: true, edge: "rgba(20,99,184,.35)" }); }
      if (k === 0) { V(g.a, "a₁", COL.a); V(g.b, "a₂", COL.b); V(g.c, "a₃", COL.c); return; }
      if (k === 1) V(g.a, "a₁", old, { w: 2 }); V(g.u, "u₁", COL.a, { w: 4.5 }); if (k === 1) { V(g.b, "a₂", old, { w: 2 }); V(g.c, "a₃", old, { w: 2 }); }
      if (k === 2 || k === 3) { V(g.b, "a₂", k === 2 ? COL.b : old, { w: 2.5 }); if (norm(g.p) > 1e-6) { V(g.p, k === 2 ? "正射影" : "", "#6d5bb0", { w: 3 }); D(g.b, g.p); right(g.p, mul(g.u, -Math.sign(dot(g.b, g.u))), g.w); } V(g.v, k === 2 ? "引いた残り" : "", k === 2 ? "#d98a5f" : old, { w: 3 }); D(g.b, g.v); }
      if (k >= 3) V(g.w, "u₂", COL.b, { w: 4.5 });
      if (k >= 4 && k <= 6) { V(g.c, "a₃", k < 6 ? COL.c : old, { w: 2.5 }); if (norm(g.q) > 1e-6) { V(g.q, "正射影", "#6d5bb0", { w: 3 }); D(g.c, g.q); right(g.q, mul(g.q, -1 / norm(g.q)), g.z); } }
      if (k === 5) { V(g.r, "引いた残り", "#5a9c76", { w: 3 }); D(g.c, g.r); } if (k === 6) { V(g.z, "u₃", COL.c, { w: 4.5 }); right(O, g.u, g.w); right(O, g.w, g.z); right(O, g.u, g.z); }
    });
    const res = el("div", { class: "res", "aria-live": "polite" }), B = (n, i) => `<b><i>${n}</i></b><sub>${i}</sub>`, sr = v => { const m = Math.round(v * v * 1e6) / 1e6, r = Math.sqrt(m); return Math.abs(r - Math.round(r)) < 1e-9 ? num(r) : Number.isInteger(m) ? `√${m}` : fmt(v, 3); };
    const upd = () => {
      const g = G(); sp.size = Math.max(1.7, ...A.map(norm)) * 0.8; let h = `<div>手順 ${k}：${s3[k]}</div><div class="m">${B("a", 1)} = ${vecText(g.a)}，${B("a", 2)} = ${vecText(g.b)}，${B("a", 3)} = ${vecText(g.c)}</div>`;
      if (k >= 1) h += `<div class="m">|${B("a", 1)}| = ${sr(norm(g.a))}，${B("u", 1)} = ${vecText(g.u, 3)}</div>`; if (k >= 2) h += `<div class="m">${B("a", 2)} · ${B("u", 1)} = ${fmt(dot(g.b, g.u), 3)}，残り ${vecText(g.v, 3)}</div>`; if (k >= 3) h += `<div class="m">${B("u", 2)} = ${vecText(g.w, 3)}</div>`;
      if (k >= 4) h += `<div class="m">${B("a", 3)} · ${B("u", 1)} = ${fmt(dot(g.c, g.u), 3)}，${B("a", 3)} · ${B("u", 2)} = ${fmt(dot(g.c, g.w), 3)}</div>`; if (k >= 5) h += `<div class="m">残り ${vecText(g.r, 3)}</div>`; if (k >= 6) h += `<div class="m">${B("u", 3)} = ${vecText(g.z, 3)}</div><div><b>3つのベクトルは，互いに垂直で，大きさが 1 である．</b></div>`; res.innerHTML = h; sp.redraw();
    };
    choice(side, "はじめの3つのベクトル", Q.map((q, i) => `例${i + 1}　` + q.map(v => vecText(v)).join(" ")), i => { A = Q[i]; upd(); }); const K = slider(side, "手順", 0, 6, 1, 0, v => { k = v; upd(); }), b = el("div", { class: "btns" }); side.append(b);
    button(b, "1つ戻る", () => { k = Math.max(0, k - 1); K.set(k); upd(); }); button(b, "次の手順", () => { k = Math.min(6, k + 1); K.set(k); upd(); }); const c = el("div", { class: "btns" }); side.append(c); player(c, d => { sp.yaw += d * 0.6; sp.redraw(); }); c.firstChild.title = "図をゆっくり回す"; side.append(el("div", { class: "key" }, "「再生」は，図をゆっくり回す．")); side.append(res); upd();
  },
  qs: [["手順 5 で，<b><i>a</i></b><sub>3</sub> から正射影を引くと，なぜ平面に垂直になるか．", "正射影は，<b><i>a</i></b><sub>3</sub> の先から平面に下ろした垂線の足までのベクトルである．足から先に向かうベクトルが残るので，平面に垂直になる．"],
  ["ベクトルの順番を入れかえても，同じ <b><i>u</i></b><sub>1</sub>，<b><i>u</i></b><sub>2</sub>，<b><i>u</i></b><sub>3</sub> になるか．", "一般には，ちがうものになる．はじめのベクトルの向きが <b><i>u</i></b><sub>1</sub> になるので，順番によって結果が変わる．答案では，問題の順番のとおりに計算する．"],
  ["3つのベクトルが1次従属だと，どこで計算ができなくなるか．", "引いた残りが零ベクトルになり，大きさでわれなくなる．例えば <b><i>a</i></b><sub>3</sub> が <b><i>a</i></b><sub>1</sub>，<b><i>a</i></b><sub>2</sub> の平面の上にあると，手順 6 ができない．"]]
});
