SIMS.push({
  short: "回転体(y = x)", title: "直線 y = x のまわりの回転体の体積",
  lead: "曲線と直線 <i>y</i> = <i>x</i> で囲まれた図形を，直線 <i>y</i> = <i>x</i> のまわりに回転する．直線にそった長さ <i>t</i> を使って，直線に垂直な円板を足し合わせる．",
  make(fig, side) {
    const P = Math.PI, r2 = Math.SQRT2, F = [
      { n: "y = x²(0 ≦ x ≦ 1)", f: x => x * x, b: 1, ex: `${frac("√2", "60")}π`, ph: `${frac("<i>x</i> − <i>x</i>²", "√2")}`, dt: `${frac("1 + 2<i>x</i>", "√2")} d<i>x</i>` },
      { n: "y = √x(0 ≦ x ≦ 1)", f: x => Math.sqrt(x), b: 1, ex: `${frac("√2", "60")}π`, ph: `${frac("√<i>x</i> − <i>x</i>", "√2")}`, dt: `${frac("1", "√2")}( 1 + ${frac("1", "2√<i>x</i>")} ) d<i>x</i>` },
      { n: "y = x + sin x(0 ≦ x ≦ π)", f: x => x + Math.sin(x), b: P, ex: `${frac("√2", "4")}π²`, ph: `${frac("sin <i>x</i>", "√2")}`, dt: `${frac("2 + cos <i>x</i>", "√2")} d<i>x</i>` }];
    let q = F[0], u = 0.5, w = 240, n = 0; const pt = x => { const y = q.f(x); return [(x + y) / r2, (y - x) / r2]; }, U = i => { const z = i; return q.b * (1 - Math.cos(P * z)) / 2; }, N = 40;
    const box = pair(fig), fl = new Plot(box, { ratio: 1, equal: true, label: "もとの図形" }, g => g.clip(() => {
      const L = []; for (let i = 0; i <= 80; i++) { const x = U(i / 80); L.push([x, q.f(x)]); } g.path([...L, [0, 0]], { fill: COL.fill, c: "none" }); g.path([[-9, -9], [9, 9]], { c: COL.c, w: 2 }); g.path(L, { w: 3 }); const x = u * q.b, y = q.f(x), h = (x + y) / 2; g.path([[x, y], [h, h]], { c: COL.b, w: 4 }); g.dot(x, y, {}); g.dot(h, h, {}); g.text("P", x, y, { dx: y > x ? -14 : 8, dy: y > x ? -8 : 10 }); g.text("H", h, h, { dx: y > x ? 8 : -16, dy: y > x ? 10 : -8 });
    }));
    const sp = new Space(box, { ratio: 1, len: 0, size: 1.45, yaw: -0.5, pit: 0.35, label: "回転体" }, s => {
      const T = pt(q.b)[0], k = 3.4 / T, m = T / 2, W = w * P / 180, at = (t, r, a) => { const e = r * Math.cos(a) * k, z = Math.abs(r) * Math.sin(a) * k, c = (t - m) * k; return [(c - e) / r2, z, (c + e) / r2]; };        // 直線 y = x の向きを,画面で右上がりにする
      const S = Math.max(2, Math.round(w / 9)); s.seg(at(-0.12 * T, 0, 0), at(1.12 * T, 0, 0), { c: COL.c, w: 2.5 }); s.text3("y = x", at(1.1 * T, 0, 0), { c: COL.c, dx: -30, dy: -8 });
      if (n) for (let i = 0; i < n; i++) { const t0 = T * i / n, t1 = T * (i + 1) / n, r = Math.abs(rad((t0 + t1) / 2)); for (let j = 0; j < S; j++) { const a = W * j / S, b = W * (j + 1) / S; s.poly([at(t0, r, a), at(t1, r, a), at(t1, r, b), at(t0, r, b)], [104, 166, 230], { edge: "rgba(30,60,95,.35)" }); for (const t of [t0, t1]) s.poly([at(t, 0, 0), at(t, r, a), at(t, r, b)], [150, 194, 240]); } }
      else for (let i = 0; i < N; i++) { const [t0, a0] = pt(U(i / N)), [t1, a1] = pt(U((i + 1) / N)); for (let j = 0; j < S; j++) { const a = W * j / S, b = W * (j + 1) / S; s.poly([at(t0, a0, a), at(t1, a1, a), at(t1, a1, b), at(t0, a0, b)], [104, 166, 230]); } if (w < 360) for (const a of [0, W]) s.poly([at(t0, 0, a), at(t1, 0, a), at(t1, a1, a), at(t0, a0, a)], [240, 190, 160]); }
      const [t, r] = pt(u * q.b), C = []; for (let j = 0; j <= 48; j++) C.push(at(t, r, P * j / 24)); s.line(C, { c: COL.b, w: 2.5, up: 0.06 }); s.seg(at(t, 0, 0), at(t, r, W), { c: COL.b, w: 3, up: 0.06 });
    });
    const rad = t => { let a = 0, b = q.b; for (let i = 0; i < 40; i++) { const c = (a + b) / 2; pt(c)[0] < t ? a = c : b = c; } return pt((a + b) / 2)[1]; }, res = el("div", { class: "res", "aria-live": "polite" });
    fig.append(el("div", { class: "key" }, "はじめの図：もとの図形と，直線に下ろした垂線 PH．次の図：回転体(指やマウスで回せる)．"));
    const upd = () => {
      const v = q.f(q.b), m = 0.12 * q.b; fl.x = [-m, q.b + m]; fl.y = [-m, Math.max(v, q.f(q.b * 0.6)) + m]; const K = 4000; let V = 0, B = 0; for (let i = 0; i < K; i++) { const a = pt(U(i / K)), b = pt(U((i + 1) / K)), c = pt(U((i + 0.5) / K)); V += P * c[1] ** 2 * (b[0] - a[0]); B += P * c[1] ** 2 * (U((i + 1) / K) - U(i / K)); }
      const T = pt(q.b)[0]; let D = 0; for (let i = 0; i < n; i++) D += P * rad(T * (i + 0.5) / n) ** 2 * T / n; const [t, r] = pt(u * q.b);
      res.innerHTML = `<div><i>x</i> = ${fmt(u * q.b)} のとき，PH = <b>${fmt(Math.abs(r), 3)}</b>，<i>t</i> = ${fmt(t, 3)}，円板の面積 π PH² = ${fmt(P * r * r, 3)}</div><div class="m">PH = ${q.ph}</div><div class="m">d<i>t</i> = ${q.dt}</div><div>体積：<span class="m"><i>V</i> = ∫ π PH² d<i>t</i> = ${q.ex} ≒ <b>${fmt(V, 4)}</b></span></div>${n ? `<div>${n} 枚の円板の和：${fmt(D, 4)}</div>` : ""}<div>まちがえて d<i>t</i> を d<i>x</i> のまま計算した値：${fmt(B, 4)}</div>`; fl.redraw(); sp.redraw();
    };
    choice(side, "曲線", F.map(f => f.n), i => { q = F[i]; upd(); }); const X = slider(side, "P の位置", 0, 1, 0.01, u, v => { u = v; upd(); }), A = slider(side, "回した角(°)", 10, 360, 5, w, v => { w = v; upd(); }); slider(side, "円板の枚数(0 はなめらか)", 0, 30, 1, n, v => { n = v; upd(); });
    const b = el("div", { class: "btns" }); side.append(b); player(b, d => { w = w >= 360 ? 10 : Math.min(360, w + d * 90); A.set(w); upd(); return w < 360; }); side.append(res); upd();
  },
  qs: [["体積の式で，d<i>t</i> を d<i>x</i> のままにしてはいけないのはなぜか．", "円板の厚みは，回転の軸である直線 <i>y</i> = <i>x</i> にそって測るからである．<i>x</i> 軸にそった長さ d<i>x</i> とはちがうので，<i>t</i> = (<i>x</i> + <i>y</i>)/√2 を微分して d<i>t</i> を <i>x</i> で表す．"],
  ["PH の長さは，どのようにして求められるか．", "点 P(<i>x</i>, <i>y</i>) と直線 <i>x</i> − <i>y</i> = 0 の距離の公式から，PH = |<i>x</i> − <i>y</i>|/√2 である．"],
  ["<i>y</i> = <i>x</i>² と <i>y</i> = √<i>x</i> で，体積が同じになるのはなぜか．", "2つの曲線は，直線 <i>y</i> = <i>x</i> について対称だからである．回転すると同じ立体になる．"]]
});
