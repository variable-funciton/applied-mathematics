SIMS.push({
  short: "過渡現象", title: "電気回路の過渡現象",
  lead: "スイッチを入れた直後から，電流や電圧が落ち着くまでの変化を見る．スイッチを入れる前は，電流もコンデンサの電荷も 0 とする(放電のときは，コンデンサを電圧 <i>E</i> まで充電しておく)．",
  make(fig, side) {
    const v = { E: 10, R: 800, L: 200, C: 10 }, D = (a, b) => frac("d" + a, "d" + b), i = "<i>i</i>", R = "<i>R</i>", C = "<i>C</i>", L = "<i>L</i>", E = "<i>E</i>", t = "<i>t</i>", vc = "<i>v</i><sub>C</sub>";
    const M = [
      { n: "RC直列回路(充電)", T: 60, use: "ERC", eq: `${R}${C}${D(vc, t)} + ${vc} = ${E}`, tau: () => v.R * v.C / 1000, tt: `${R}${C}`, sol: `${vc} = ${E}( 1 − <i>e</i><sup>−${t}/${R}${C}</sup> )，${i} = ${frac(E, R)}<i>e</i><sup>−${t}/${R}${C}</sup>`, V: s => v.E * (1 - Math.exp(-s)), I: s => v.E / v.R * Math.exp(-s), vn: "コンデンサの電圧 v(V)" },
      { n: "RC直列回路(放電)", T: 60, use: "ERC", eq: `${R}${C}${D(vc, t)} + ${vc} = 0`, tau: () => v.R * v.C / 1000, tt: `${R}${C}`, sol: `${vc} = ${E}<i>e</i><sup>−${t}/${R}${C}</sup>，${i} = −${frac(E, R)}<i>e</i><sup>−${t}/${R}${C}</sup>`, V: s => v.E * Math.exp(-s), I: s => -v.E / v.R * Math.exp(-s), vn: "コンデンサの電圧 v(V)" },
      { n: "RL直列回路", T: 20, R0: 100, L0: 400, use: "ERL", eq: `${L}${D(i, t)} + ${R}${i} = ${E}`, tau: () => v.L / v.R, tt: frac(L, R), sol: `${i} = ${frac(E, R)}( 1 − <i>e</i><sup>−${R}${t}/${L}</sup> )，<i>v</i><sub>L</sub> = ${E}<i>e</i><sup>−${R}${t}/${L}</sup>`, V: s => v.E * Math.exp(-s), I: s => v.E / v.R * (1 - Math.exp(-s)), vn: "コイルの電圧 v(V)" },
      { n: "RLC直列回路", T: 60, R0: 100, L0: 200, use: "ERLC", eq: `${L}${frac("d²<i>q</i>", "d" + t + "²")} + ${R}${D("<i>q</i>", t)} + ${frac("1", C)}<i>q</i> = ${E}`, vn: "コンデンサの電圧 v(V)" }];
    let m = M[0], s = 0, V = [], I = []; const N = 6000;
    const at = (A, x) => A[Math.min(N, Math.max(0, Math.round(x / m.T * N)))], line = (p, A, k) => { const c = []; for (let j = 0; j <= N; j += 5) c.push([j * m.T / N, A[j]]); p.path(c, { c: k ? "#c5a18f" : "#a9c3df", w: 1.5 }); p.path(c.filter(z => z[0] <= s), { c: k ? COL.b : COL.a, w: 3 }); p.dot(s, at(A, s), { c: k ? COL.b : COL.a }); };
    const mark = (p, A) => { if (!m.tau) return; const T = m.tau(); p.path([[0, A[0]], [T, A[N * 0 + A.length - 1]]], { c: COL.c, w: 1.4, dash: [6, 4] }); p.path([[T, p.yr[0]], [T, p.yr[1]]], { c: COL.c, w: 1.2, dash: [3, 3] }); p.dot(T, at(A, T), { c: COL.c, r: 4 }); p.text("τ", T, p.yr[1], { dy: 10, dx: 5, c: COL.c }); };
    const pv = new Plot(fig, { ratio: 0.4, xl: "t (ms)", yl: "v", label: "電圧のグラフ" }, p => p.clip(() => { mark(p, V.concat([V.inf])); line(p, V, 0); })), kv = el("div", { class: "key" });
    const pi = new Plot(fig, { ratio: 0.4, xl: "t (ms)", yl: "i", label: "電流のグラフ" }, p => p.clip(() => { mark(p, I.concat([I.inf])); line(p, I, 1); }));
    fig.insertBefore(kv, fig.firstChild); fig.insertBefore(el("div", { class: "key" }, "電流 i(mA)"), pi.wrap);
    const res = el("div", { class: "res", "aria-live": "polite" });
    const upd = () => {
      kv.textContent = m.vn; V = []; I = []; let h = `<div class="m">${m.eq}</div>`;
      if (m.tau) { const T = m.tau(); for (let j = 0; j <= N; j++) { const z = j * m.T / N / T; V.push(m.V(z)); I.push(1000 * m.I(z)); } V.inf = m.V(1e3); I.inf = 1000 * m.I(1e3); h += `<div class="m">${m.sol}</div><div>時定数：<span class="m"><i>τ</i> = ${m.tt} = <b>${fmt(T)} ms</b></span></div><div><i>t</i> = <i>τ</i> で，変化の約 63.2 % が終わる(緑の点)．緑の破線は，<i>t</i> = 0 での接線である．</div>`; }
      else {
        const Lh = v.L / 1000, Cf = v.C / 1e6, dt = m.T / 1000 / N, f = (_, [q, c]) => [c, (v.E - v.R * c - q / Cf) / Lh]; let y = [0, 0]; for (let j = 0; j <= N; j++) { V.push(y[0] / Cf); I.push(1000 * y[1]); y = rk4(f, 0, y, dt); }
        const d = v.R * v.R - 4 * Lh / Cf, r = 2 * Math.sqrt(Lh / Cf), k = Math.abs(d) < 1e-6 ? "臨界制動" : d < 0 ? "振動しながら落ち着く(減衰振動)" : "振動しないで落ち着く(過制動)";
        h += `<div>判別式：<span class="m">${R}² − ${frac("4" + L, C)} = ${num(Math.round(d))}</span></div><div><b>${k}</b></div><div>境目の抵抗：<span class="m">2√(${L}/${C}) = ${fmt(r, 1)} Ω</span></div>` + (d < -1e-6 ? `<div>振動の周期：${fmt(2 * Math.PI / (Math.sqrt(-d) / 2 / Lh) * 1000)} ms</div>` : "");
      }
      res.innerHTML = h + `<div><i>t</i> = ${fmt(s, 1)} ms のとき，電圧 ${fmt(at(V, s))} V，電流 ${fmt(at(I, s))} mA</div>`;
      const g = (p, A) => { const a = Math.min(0, ...A), b = Math.max(0, ...A), e = (b - a) * 0.12; p.x = [0, m.T]; p.y = [a - (a < 0 ? e : e / 2), b + e]; p.redraw(); }; g(pv, V); g(pi, I);
    };
    choice(side, "回路", M.map(q => q.n), j => { m = M[j]; s = 0; pl.stop(); v.R = m.R0 || 800; v.L = m.L0 || 200; P.R.set(v.R); P.L.set(v.L); mk(); upd(); });
    const P = {}, S = (k, l, a, b, c) => { P[k] = slider(side, l, a, b, c, v[k], z => { v[k] = z; upd(); }); }; S("E", "電圧 <i>E</i>(V)", 1, 20, 1); S("R", "抵抗 <i>R</i>(Ω)", 50, 1000, 50); S("L", "<i>L</i>(mH)", 50, 500, 50); S("C", "<i>C</i>(μF)", 5, 20, 1);
    const tb = el("div"); side.append(tb); let ts; const b = el("div", { class: "btns" }); side.append(b);
    const mk = () => { for (const k in P) P[k].show(m.use.includes(k)); tb.textContent = ""; ts = slider(tb, "時刻(ms)", 0, m.T, 0.1, s, z => { s = z; upd(); }); };
    const pl = player(b, d => { s += d * m.T / 6; if (s >= m.T) { s = m.T; ts.set(s); upd(); return false; } ts.set(s); upd(); }); button(b, "はじめにもどす", () => { pl.stop(); s = 0; ts.set(0); upd(); }); mk(); side.append(res); upd();
  },
  qs: [["RC直列回路の充電で，抵抗 <i>R</i> を2倍にすると，時定数と，はじめの電流はどうなるか．", "時定数 <i>τ</i> = <i>RC</i> は2倍になり，充電がゆっくりになる．はじめの電流 <i>E</i>/<i>R</i> は半分になる．"],
  ["時定数の何倍の時間がたてば，変化の 99 % が終わるか．", "<i>e</i><sup>−<i>n</i></sup> = 0.01 より <i>n</i> = log 100 ≒ 4.6 なので，約 4.6 倍である．5 <i>τ</i> たてば，ほぼ落ち着いたとみてよい．"],
  ["RLC直列回路で，<i>L</i> = 200 mH，<i>C</i> = 5 μF のとき，振動しなくなる境目の抵抗は何 Ω か．", "特性方程式 <i>Lλ</i>² + <i>Rλ</i> + 1/<i>C</i> = 0 の判別式が 0 になる抵抗で，2√(0.2/0.000005) = 2 × 200 = 400 Ω である．"]]
});
