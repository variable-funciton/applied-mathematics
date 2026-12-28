SIMS.push({
  short: "整級数の収束域", title: "マクローリン展開と収束域",
  lead: "マクローリン展開を <i>x<sup>N</sup></i> の項までで止めた多項式が，もとの関数にどこまで近いかを見る．<i>N</i> を増やすと合う範囲が広がるが，収束域の外では，いくら増やしても近づかない．",
  make(fig, side) {
    const X = "<i>x</i>", F = [
      { n: "eˣ", f: Math.exp, c: k => k ? null : 1, C: (() => { const c = [1]; for (let i = 1; i <= 40; i++) c.push(c[i - 1] / i); return c; })(), r: Infinity, x: [-5, 5], y: [-4, 12], e: `1 + ${X} + ${frac(X + "²", "2!")} + ${frac(X + "³", "3!")} + …`, d: "すべての実数 <i>x</i>" },
      { n: "sin x", f: Math.sin, C: (() => { const c = [0]; let g = 1; for (let i = 1; i <= 40; i++) { g /= i; c.push(i % 2 ? (i % 4 === 1 ? g : -g) : 0); } return c; })(), r: Infinity, x: [-10, 10], y: [-3, 3], e: `${X} − ${frac(X + "³", "3!")} + ${frac(X + "⁵", "5!")} − …`, d: "すべての実数 <i>x</i>" },
      { n: "log(1 + x)", f: x => x > -1 ? Math.log(1 + x) : NaN, C: Array.from({ length: 41 }, (_, i) => i ? (i % 2 ? 1 : -1) / i : 0), r: 1, x: [-1.6, 2.6], y: [-3.5, 2.5], e: `${X} − ${frac(X + "²", "2")} + ${frac(X + "³", "3")} − …`, d: "−1 &lt; <i>x</i> ≦ 1", ok: x => x > -1 && x <= 1 },
      { n: "1/(1 − x)", f: x => x === 1 ? NaN : 1 / (1 - x), C: Array(41).fill(1), r: 1, x: [-2.2, 2.2], y: [-4, 6], e: `1 + ${X} + ${X}² + ${X}³ + …`, d: "−1 &lt; <i>x</i> &lt; 1", ok: x => Math.abs(x) < 1, br: 1 },
      { n: "1/(1 + x²)", f: x => 1 / (1 + x * x), C: Array.from({ length: 41 }, (_, i) => i % 2 ? 0 : i % 4 ? -1 : 1), r: 1, x: [-2.4, 2.4], y: [-1, 2], e: `1 − ${X}² + ${X}⁴ − ${X}⁶ + …`, d: "−1 &lt; <i>x</i> &lt; 1", ok: x => Math.abs(x) < 1 }];
    let q = F[0], n = 3, x = 1, E; const p = (t, m = n) => { let s = 0; for (let i = m; i >= 0; i--) s = s * t + q.C[i]; return s; };
    const pl = new Plot(fig, { ratio: 0.66, label: "関数と近似多項式" }, g => g.clip(() => {
      if (isFinite(q.r)) { g.path([[-q.r, -99], [q.r, -99], [q.r, 99], [-q.r, 99]], { fill: "rgba(47,125,79,.1)", c: "none" }); for (const s of [-1, 1]) g.path([[s * q.r, -99], [s * q.r, 99]], { c: COL.c, w: 1.3, dash: [5, 4] }); }
      const a = q === F[2] ? -0.99999 : g.xr[0]; if (q.br) { g.fn(q.f, g.xr[0], q.br - 0.01, { c: "#8e99a6", w: 4 }); g.fn(q.f, q.br + 0.01, g.xr[1], { c: "#8e99a6", w: 4 }); } else g.fn(q.f, a, g.xr[1], { c: "#8e99a6", w: 4 }); g.fn(t => p(t), ...g.xr, { w: 2.2 });
      const v = q.f(x); if (isFinite(v)) { g.path([[x, v], [x, p(x)]], { c: COL.b, w: 2 }); g.dot(x, v, { c: COL.sub }); } g.dot(x, p(x), {});
    }));
    const er = new Plot(fig, { x: [-0.5, 40.5], ratio: 0.3, xl: "N", yl: "x の点での多項式の値", label: "N を増やしたときの値" }, g => g.clip(() => { const v = q.f(x); if (isFinite(v)) g.path([[-1, v], [99, v]], { c: "#8e99a6", w: 2 }); const P = []; for (let i = 0; i <= 40; i++) P.push([i, p(x, i)]); g.path(P, { c: "#a9c3df", w: 1.2 }); P.forEach(z => g.dot(...z, { r: z[0] === n ? 5.5 : 2.5, c: z[0] === n ? COL.b : COL.a })); }));
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      pl.x = q.x; pl.y = q.y; const v = q.f(x), s = p(x), ok = q.ok ? q.ok(x) : true, V = isFinite(v) ? v : p(x, 4), h = Math.max(0.6, Math.abs(V) * 0.8, Math.min(3, Math.abs(q.C[0] - V)) * 1.3); er.y = [V - h, V + h];
      res.innerHTML = `<div class="m">${q.e}</div><div>収束域：<span class="m">${q.d}</span></div><div><i>x</i> = ${num(x)} のとき</div><div>もとの関数：<b>${isFinite(v) ? fmt(v, 5) : "定義されない"}</b></div><div><i>N</i> = ${n} の多項式：<b>${Math.abs(s) > 1e6 ? s.toExponential(2).replace("-", "−") : fmt(s, 5)}</b></div><div>${ok ? "収束域の中なので，<i>N</i> を大きくすると近づく．" : "<b>収束域の外なので，近づかない．</b>"}</div>`; pl.redraw(); er.redraw();
    };
    choice(side, "関数", F.map(f => f.n), i => { q = F[i]; mk(); upd(); }); const N = slider(side, "次数 <i>N</i>", 0, 40, 1, n, v => { n = v; upd(); }), box = el("div"); side.append(box); const mk = () => { box.textContent = ""; x = isFinite(q.r) ? 0.8 : 2; slider(box, "<i>x</i>", q.x[0], q.x[1], 0.1, x, v => { x = v; upd(); }); }; mk();
    const b = el("div", { class: "btns" }); side.append(b); let z = 0; player(b, d => { z += d; if (z > 0.4) { z = 0; n = n >= 40 ? 0 : n + 1; N.set(n); upd(); } return n < 40; }); side.append(res, el("div", { class: "key" }, "灰色：もとの関数　青：多項式　緑の部分：収束半径の内側")); upd();
  },
  qs: [["log(1 + <i>x</i>) で，<i>x</i> = 1 と <i>x</i> = 1.2 をくらべよ．", "<i>x</i> = 1 では，ゆっくりだが log 2 ≒ 0.693 に近づく(交代級数)．<i>x</i> = 1.2 では，はじめは近くても，<i>N</i> を増やすとゆれが大きくなって離れていく．端の点は，別に調べる必要がある．"],
  ["1/(1 + <i>x</i>²) は，すべての実数で定義されるのに，収束半径が 1 なのはなぜか．", "公比 −<i>x</i>² の等比級数なので，|<i>x</i>| &lt; 1 のときだけ収束する．複素数で考えると，分母が 0 になる <i>x</i> = ±<i>i</i> までの距離が 1 だからである．"],
  ["sin <i>x</i> を <i>x</i> − <i>x</i>³/6 でおきかえてよいのは，どのようなときか．", "<i>x</i> が 0 に近いときである．極限では，分母の次数まで(分母が <i>x</i>³ なら <i>x</i>³ の項まで)の展開が必要になる．"]]
});
