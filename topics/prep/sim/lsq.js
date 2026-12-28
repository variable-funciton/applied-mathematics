SIMS.push({
  short: "最小2乗法", title: "最小2乗法と最小2乗解",
  lead: "点に最もよく合う直線 <span class='m'><i>y</i> = <i>ax</i> + <i>b</i></span> を探す．たて方向のずれを1辺とする正方形の面積の和が，最も小さくなる直線である．点は，指やマウスで動かせる．",
  make(fig, side) {
    const P = [[1, 1.4], [2, 3.2], [3, 2.6], [4, 4.6], [5, 4.4]]; let a = 0.2, b = 2.5, k = -1, sq = true;
    const pl = new Plot(fig, { x: [0, 7], y: [0, 6], ratio: 0.78, equal: true, label: "点と直線" }, g => g.clip(() => {
      if (sq) P.forEach(([x, y]) => { const e = y - (a * x + b), s = a > 0 === e > 0 ? -1 : 1, w = Math.abs(e) * s; g.path([[x, y], [x + w, y], [x + w, y - e], [x, y - e]], { fill: "rgba(194,65,12,.14)", c: "#dba287", w: 1 }); });
      g.path([[-9, -9 * a + b], [19, 19 * a + b]], { w: 3 }); P.forEach(([x, y]) => { g.path([[x, y], [x, a * x + b]], { c: COL.b, w: 2.5 }); }); P.forEach(p => g.dot(...p, { c: COL.ink, r: 7 }));
    }));
    const best = () => { const n = P.length, X = P.reduce((s, p) => s + p[0], 0), Y = P.reduce((s, p) => s + p[1], 0), XX = P.reduce((s, p) => s + p[0] ** 2, 0), XY = P.reduce((s, p) => s + p[0] * p[1], 0), d = n * XX - X * X; return { n, X, Y, XX, XY, a: d < 1e-6 ? null : (n * XY - X * Y) / d, b: d < 1e-6 ? null : (XX * Y - X * XY) / d }; };
    pl.cv.addEventListener("pointerdown", e => { const r = pl.cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; k = -1; let m = 900; P.forEach((p, i) => { const d = (pl.X(p[0]) - x) ** 2 + (pl.Y(p[1]) - y) ** 2; if (d < m) { m = d; k = i; } }); });
    pl.drag((x, y) => { if (k < 0) return; P[k] = [Math.min(6.8, Math.max(0.1, x)), Math.min(5.9, Math.max(0.1, y))].map(v => Math.round(v * 10) / 10); upd(); });
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      const E = (a, b) => P.reduce((s, [x, y]) => s + (y - a * x - b) ** 2, 0), m = best(), r = P.map(([x, y]) => a * x + b - y), S = r.reduce((s, v) => s + v, 0), T = r.reduce((s, v, i) => s + v * P[i][0], 0), hit = m.a !== null && Math.abs(E(a, b) - E(m.a, m.b)) < 1e-4;
      res.innerHTML = `<div>ずれの2乗の和：<b>${fmt(E(a, b), 3)}</b>${m.a === null ? "" : `(最小値は ${fmt(E(m.a, m.b), 3)})`}</div>${hit ? "<div><b>最小になっている．</b></div>" : ""}<div>正規方程式：<span class="m">${num(m.XX)}<i>a</i> + ${num(m.X)}<i>b</i> = ${num(m.XY)}，${num(m.X)}<i>a</i> + ${m.n}<i>b</i> = ${num(m.Y)}</span></div><div>ずれのベクトル <span class="m"><i>A</i><b><i>x</i></b> − <b><i>b</i></b></span> と，<i>A</i> の列との内積：${fmt(T, 3)}，${fmt(S, 3)}</div><div>最小のときは，どちらも 0 になる(垂直)．</div>`; pl.redraw();
    };
    const A = slider(side, "傾き <i>a</i>", -2, 2, 0.01, a, v => { a = v; upd(); }), B = slider(side, "切片 <i>b</i>", -3, 7, 0.01, b, v => { b = v; upd(); }), bb = el("div", { class: "btns" }); side.append(bb);
    button(bb, "最小になる直線にする", () => { const m = best(); if (m.a === null) return; a = m.a; b = m.b; A.set(a); B.set(b); upd(); }); check(side, "ずれを1辺とする正方形をかく", true, v => { sq = v; pl.redraw(); }); side.append(res, el("div", { class: "key", html: "<i>A</i> は，1列目に <i>x</i> 座標，2列目に 1 をならべた行列．<b><i>x</i></b> は <i>a</i>，<i>b</i> をならべたベクトル，<b><i>b</i></b> は <i>y</i> 座標をならべたベクトルである．" })); upd();
  },
  qs: [["まず自分で <i>a</i>，<i>b</i> を動かして，ずれの2乗の和をできるだけ小さくせよ．そのあとボタンで答え合わせをせよ．", "傾きと切片を交互に少しずつ動かすと，最小値に近づく．ボタンの直線は，正規方程式の解である．"],
  ["1つの点だけを，直線から大きく離すとどうなるか．", "直線がその点のほうに大きく引かれる．ずれを2乗するので，大きいずれの影響が強いからである．"],
  ["最小のとき，ずれのベクトルが <i>A</i> の列と垂直になるのはなぜか．", "<i>A</i><b><i>x</i></b> は <i>A</i> の列で生成される平面(部分空間)の上を動く．<b><i>b</i></b> に最も近い点は，<b><i>b</i></b> からその平面に下ろした垂線の足だからである．"]]
});
