"""② ラプラス変換 発展
  1. ブロムウィッチ積分と留数による逆変換
  2. 分岐点・無限個の極がある場合

規約:F(s) = ∫_0^∞ f(t) e^{-st} dt。f は区分的になめらかで, |f(t)| ≦ M e^{αt} とする。√s は主値(−π < arg s < π, 負の実軸に切り込み)。
"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy.special import erfc

from common import C1, C2, C3, C4, GRAY, fmt_c, layout, show, trapz
from topics.fourier_apps import refs
from topics import hyperbolic
from topics.fourier_kernels import page_refs

PI = np.pi

# ------------------------------------------------------------
# 1. 極だけをもつ例。poles:[(極, その極での F(s)e^{st} の留数を与える関数, 位数)]
# ------------------------------------------------------------
EX = {
    "1/(s+1)": dict(
        tex=r"\frac{1}{s+1}", F=lambda s: 1 / (s + 1), ftex=r"e^{-t}",
        poles=[(-1 + 0j, lambda t: np.exp(-t), 1)]),
    "(s+3)/((s+1)(s−1))": dict(
        tex=r"\frac{s+3}{(s+1)(s-1)}", F=lambda s: (s + 3) / ((s + 1) * (s - 1)), ftex=r"2e^{t}-e^{-t}",
        poles=[(1 + 0j, lambda t: 2 * np.exp(t), 1), (-1 + 0j, lambda t: -np.exp(-t), 1)]),
    "1/(s(s+1)²)(2位の極)": dict(
        tex=r"\frac{1}{s(s+1)^2}", F=lambda s: 1 / (s * (s + 1) ** 2), ftex=r"1-(1+t)e^{-t}",
        poles=[(0j, lambda t: np.ones_like(t), 1), (-1 + 0j, lambda t: -(1 + t) * np.exp(-t), 2)]),
    "2/((s+1)²+4)(共役な極)": dict(
        tex=r"\frac{2}{(s+1)^2+4}", F=lambda s: 2 / ((s + 1) ** 2 + 4), ftex=r"e^{-t}\sin2t",
        poles=[(-1 + 2j, lambda t: np.exp((-1 + 2j) * t) / 2j, 1), (-1 - 2j, lambda t: -np.exp((-1 - 2j) * t) / 2j, 1)]),
    "s/(s²+4)(虚軸上の極)": dict(
        tex=r"\frac{s}{s^2+4}", F=lambda s: s / (s ** 2 + 4), ftex=r"\cos2t",
        poles=[(2j, lambda t: np.exp(2j * t) / 2, 1), (-2j, lambda t: np.exp(-2j * t) / 2, 1)]),
}


def line_integral(F, c, W, t, n=8001):
    """(1/2πi)∫_{c-iW}^{c+iW} F(s)e^{st} ds。F(s̄) = F(s) の共役なので, 上半分の実部の2倍になる"""
    w = np.linspace(0, W, n)
    s = c + 1j * w
    Fs = F(s)
    return np.array([trapz(np.real(Fs * np.exp(s * tk)), w) for tk in np.atleast_1d(t)]) / PI


def res_line(ex, c, t):
    """縦線 Re s = c の積分の値(W → ∞):t > 0 は左側の極の留数の和, t < 0 は右側の極の留数の和の符号を変えたもの"""
    t = np.asarray(t, float)
    left = sum((np.real(r(t)) for p, r, _ in ex["poles"] if p.real < c), np.zeros_like(t))
    right = sum((np.real(r(t)) for p, r, _ in ex["poles"] if p.real > c), np.zeros_like(t))
    return np.where(t > 0, left, np.where(t < 0, -right, (left - right) / 2))


def closed_parts(ex, c, R, t, n=20001):
    """中心 c, 半径 R の半円(t > 0 は左, t < 0 は右)で閉じたときの, 縦線・円弧の積分(1/2πi を掛けた値)と, 内部の留数の和(向きつき)"""
    w = np.linspace(-R, R, n)
    s = c + 1j * w
    line = trapz(ex["F"](s) * np.exp(s * t), w) / (2 * PI)
    if t >= 0:
        th = np.linspace(PI / 2, 3 * PI / 2, n)
        sg = 1
        inside = [k for k, (p, _, _) in enumerate(ex["poles"]) if p.real < c and abs(p - c) < R]
    else:
        th = np.linspace(PI / 2, -PI / 2, n)
        sg = -1
        inside = [k for k, (p, _, _) in enumerate(ex["poles"]) if p.real > c and abs(p - c) < R]
    z = c + R * np.exp(1j * th)
    arc = trapz(ex["F"](z) * np.exp(z * t) * 1j * (z - c), th) / (2j * PI)
    tot = sg * sum((complex(ex["poles"][k][1](np.array(float(t)))) for k in inside), 0j)
    return line, arc, tot, th


def s_plane(fig, lim, title=None, height=380):
    fig.add_hline(y=0, line=dict(color=GRAY, width=1))
    fig.add_vline(x=0, line=dict(color=GRAY, width=1))
    return layout(fig, title=title, height=height, equal=True, xlab="Re s", ylab="Im s", xrange=(-lim, lim), yrange=(-lim, lim))


def pole_trace(poles, name="極", color=C2):
    return go.Scatter(x=[p.real for p in poles], y=[p.imag for p in poles], mode="markers", name=name,
                      marker=dict(symbol="x", size=12, color=color, line=dict(width=3)))


def arc_table(ex, c, t, Rs=(5, 10, 20, 50, 100)):
    """半円の積分の大きさと, 2通りの見積もり(どれも 1/(2π) を掛けた値)"""
    rows = []
    for R in Rs:
        _, arc, _, th = closed_parts(ex, c, float(R), t)
        m = float(np.max(np.abs(ex["F"](c + R * np.exp(1j * th)))))
        rows.append((R, m, abs(arc), m * R / 2 * np.exp(c * t), m * np.exp(c * t) / (2 * abs(t))))
    return rows


def jordan_steps():
    """半円の積分が 0 に近づくこと(ジョルダンの補題)の説明"""
    st.markdown("半円の上での $|F(s)|$ の最大値を $M_R$ とし, $M_R\\to0\\ (R\\to\\infty)$ とする。"
                "たとえば $F(s)=\\dfrac{1}{s+1}$ なら, $M_R$ はおよそ $\\dfrac1R$ である。")
    st.markdown("**これだけでは足りない**  半円の長さは $\\pi R$ で, $R$ とともに伸びる。左側で $|e^{st}|\\le e^{ct}$ であることだけを使うと")
    st.latex(r"\left|\int_{\text{半円}}F(s)e^{st}\,ds\right|\le M_R\cdot e^{ct}\cdot\pi R")
    st.markdown("となるが, $M_R\\approx\\dfrac1R$ のとき右辺は $\\pi e^{ct}$ くらいのままで, $0$ に近づかない。"
                "そこで, **$e^{st}$ が半円の上でどれだけ小さくなるか**まで使う。")
    st.markdown("**手順1:$|e^{st}|$ を角で表す**  半円の上端から測った角を $\\varphi$ とし, $s=c+Re^{i\\left(\\frac\\pi2+\\varphi\\right)}\\ (0\\le\\varphi\\le\\pi)$ と置く。"
                "$\\mathrm{Re}\\,s=c-R\\sin\\varphi$, $|ds|=R\\,d\\varphi$ なので")
    st.latex(r"|e^{st}|=e^{t\,\mathrm{Re}\,s}=e^{ct}e^{-Rt\sin\varphi}\ \Longrightarrow\ "
             r"\left|\int_{\text{半円}}F(s)e^{st}\,ds\right|\le M_Re^{ct}\int_0^\pi e^{-Rt\sin\varphi}R\,d\varphi=2M_Re^{ct}R\int_0^{\pi/2}e^{-Rt\sin\varphi}\,d\varphi")
    st.caption("最後の等号は, $\\sin\\varphi$ のグラフが $\\varphi=\\dfrac\\pi2$ について左右対称だから。")
    st.markdown("**手順2:$\\sin\\varphi$ を直線で下からおさえる**  $0\\le\\varphi\\le\\dfrac\\pi2$ で $\\sin\\varphi$ のグラフは上に凸なので, 両端を結ぶ直線より上にある(左の図)。")
    st.latex(r"\sin\varphi\ge\frac{2}{\pi}\varphi\ \Longrightarrow\ e^{-Rt\sin\varphi}\le e^{-2Rt\varphi/\pi}")
    st.markdown("**手順3:積分する**  右辺はそのまま積分できる。")
    st.latex(r"R\int_0^{\pi/2}e^{-2Rt\varphi/\pi}\,d\varphi=R\cdot\frac{\pi}{2Rt}\left(1-e^{-Rt}\right)\le\frac{\pi}{2t}")
    st.markdown("長さから出てきた $R$ が, 積分から出てくる $\\dfrac1R$ と**打ち消し合う**。よって")
    st.latex(r"\boxed{\ \left|\int_{\text{半円}}F(s)e^{st}\,ds\right|\le\frac{\pi e^{ct}}{t}\,M_R\ \to\ 0\quad(R\to\infty,\ t>0)\ }")
    st.markdown("これを**ジョルダンの補題**という。$t<0$ のときも, 右の半円で同じ計算をすると $\\dfrac{\\pi e^{ct}}{|t|}M_R$ でおさえられる。")
    x = st.slider("Rt の値", 1, 60, 8, key="bw_jd")
    ph = np.linspace(0, PI / 2, 301)
    cA, cB = st.columns(2)
    with cA:
        fig = go.Figure(go.Scatter(x=ph, y=np.sin(ph), mode="lines", line=dict(color=C1, width=3), name="sin φ"))
        fig.add_trace(go.Scatter(x=ph, y=2 * ph / PI, mode="lines", line=dict(color=C2, width=2, dash="dash"), name="直線 2φ/π"))
        layout(fig, title="sin φ は直線より上にある", xlab="φ", height=320)
        show(fig)
    with cB:
        fig = go.Figure(go.Scatter(x=ph, y=np.exp(-x * np.sin(ph)), mode="lines", fill="tozeroy", fillcolor="rgba(31,119,180,0.15)",
                                   line=dict(color=C1, width=3), name="exp(−Rt sin φ)"))
        fig.add_trace(go.Scatter(x=ph, y=np.exp(-2 * x * ph / PI), mode="lines", line=dict(color=C2, width=2, dash="dash"), name="exp(−2Rtφ/π)"))
        layout(fig, title="半円の上での e^{st} の大きさ(e^{ct} で割った値)", xlab="φ", height=320, yrange=(0, 1.02))
        show(fig)
    st.caption("右の図:$R$ を大きくすると, $e^{st}$ が小さくならずに残るのは, 縦線とのつなぎ目($\\varphi=0$)のすぐ近くだけになる。"
               "その角の幅は $\\dfrac{1}{Rt}$ くらいなので, 弧の長さにすると $\\dfrac1t$ くらいで, $R$ が大きくなっても伸びない。")


def tab_bromwich():
    st.info("変換表や部分分数分解を使わずに, $F(s)$ から $f(t)$ を直接求める公式がある。"
            "複素平面の縦の直線に沿う積分(**ブロムウィッチ積分**)で, 値は**留数の和**になる。"
            "フーリエの積分定理(③)と留数定理(④)が, ここでラプラス変換と結びつく。")

    # ---------- 1. 反転公式 ----------
    st.subheader("1. 反転公式を導く")
    st.markdown("$f(t)$ は区分的になめらかで, $|f(t)|\\le Me^{\\alpha t}$ とする。$c>\\alpha$ をとると, $e^{-ct}f(t)$ は $t\\to\\infty$ で減衰するので, "
                "フーリエ変換ができる。")
    st.markdown("**手順1** $g(t)=e^{-ct}f(t)\\ (t>0)$, $g(t)=0\\ (t<0)$ のフーリエ変換は, ラプラス変換の値になる。")
    st.latex(r"G(\omega)=\int_{-\infty}^{\infty}g(t)e^{-i\omega t}\,dt=\int_0^{\infty}f(t)e^{-(c+i\omega)t}\,dt=F(c+i\omega)")
    st.markdown("**手順2** フーリエの積分定理(逆変換)を使う。$f$ が連続な点 $t>0$ で")
    st.latex(r"e^{-ct}f(t)=\frac{1}{2\pi}\int_{-\infty}^{\infty}F(c+i\omega)e^{i\omega t}\,d\omega"
             r"\ \Longrightarrow\ f(t)=\frac{1}{2\pi}\int_{-\infty}^{\infty}F(c+i\omega)e^{(c+i\omega)t}\,d\omega")
    st.markdown("**手順3** $s=c+i\\omega$ と置く。$c$ は定数なので $ds=i\\,d\\omega$。")
    st.latex(r"\boxed{\ f(t)=\frac{1}{2\pi i}\int_{c-i\infty}^{c+i\infty}F(s)e^{st}\,ds\ }")
    st.caption("広義積分は $\\displaystyle\\lim_{W\\to\\infty}\\int_{c-iW}^{c+iW}$ の意味。$f$ が不連続な点では左右の極限の平均になり, "
               "$t<0$ では $0$, $t=0$ では $\\dfrac{f(+0)}{2}$ になる(フーリエの積分定理と同じ)。")

    # ---------- 2. c の役目 ----------
    st.subheader("2. $c$ はどこにとるか")
    st.markdown("$c$ は, $F(s)$ の**すべての特異点より右側**にとる。右側にある限り, どの $c$ でも積分の値は同じになる"
                "(2本の縦線の間に特異点がないので, コーシーの積分定理が使える)。極の左側まで動かすと, 値が変わってしまう。動かして確かめよう。")
    k = st.columns(3)
    name = k[0].selectbox("F(s)", list(EX), key="bw_ex")
    ex = EX[name]
    c = k[1].slider("縦線の位置 c", -2.5, 2.0, 0.5, 0.1, key="bw_c")
    W = k[2].slider("積分する範囲 W(c − iW から c + iW まで)", 5, 200, 100, 5, key="bw_W")
    reals = [p.real for p, _, _ in ex["poles"]]
    if min(abs(c - x) for x in reals) < 0.05:
        c = round(c + 0.1, 1)
        st.caption(f"縦線が極を通ると積分できないので, $c={c:g}$ に動かした。")
    st.latex(rf"F(s)={ex['tex']},\qquad \mathcal L^{{-1}}[F(s)]={ex['ftex']}")
    t = np.linspace(-2, 3, 301)
    num = line_integral(ex["F"], c, W, t)
    true = np.where(t > 0, sum(np.real(r(t)) for _, r, _ in ex["poles"]), 0.0)
    cA, cB = st.columns([2, 3])
    with cA:
        fig = go.Figure(pole_trace([p for p, _, _ in ex["poles"]]))
        fig.add_trace(go.Scatter(x=[c, c], y=[-4, 4], mode="lines", line=dict(color=C1, width=3), name="積分する縦線"))
        s_plane(fig, 4)
        show(fig)
    with cB:
        fig = go.Figure(go.Scatter(x=t, y=true, mode="lines", line=dict(color=GRAY, width=5), name="正しい f(t)(t < 0 では 0)"))
        fig.add_trace(go.Scatter(x=t, y=num, mode="lines", line=dict(color=C1, width=2), name="縦線の積分(範囲 W まで)"))
        fig.add_trace(go.Scatter(x=t, y=res_line(ex, c, t), mode="lines", line=dict(color=C4, width=2, dash="dash"), name="縦線の積分(W → ∞)"))
        lo, hi = float(min(true.min(), -1)), float(max(true[t < 2.5].max(), 1))
        layout(fig, xlab="t", height=380, yrange=(lo * 1.4 - 0.3, hi * 1.4 + 0.3))
        show(fig)
    right = [p for p, _, _ in ex["poles"] if p.real > c]
    if right:
        ps = r",\ ".join(sorted({fmt_c(p, 0).replace("−", "-") for p in right}))
        st.warning(f"極 $s={ps}$ が縦線の右側にある。$t>0$ ではその留数が足りず, $t<0$ でも $0$ にならない。")
    else:
        st.success("すべての極が縦線の左側にある。$c$ を動かしても, $W\\to\\infty$ での値(橙の破線)は正しい $f(t)$ のまま変わらない。")
    st.caption("$W$ が有限だと, 青い線に波が残る。波の大きさは $e^{ct}$ に比例するので, $c$ を大きくすると, $t$ の大きいところで目立つ"
               "($W$ を大きくすれば小さくなる)。$t=0$ のまわりの波は, 不連続点でのギブス現象と同じもの。")

    # ---------- 3. 留数の和 ----------
    st.subheader("3. 半円で閉じて, 留数の和に直す")
    st.markdown("縦線の両端を大きな半円でつないで閉曲線にすると, 留数定理が使える。半円は, $e^{st}$ が小さくなる側に作る。")
    st.markdown("- $t>0$:$|e^{st}|=e^{t\\,\\mathrm{Re}\\,s}$ は左側で小さい。**左**に閉じる(反時計回り)。\n"
                "- $t<0$:右側で小さい。**右**に閉じる(時計回り)。右側に特異点はないので, 値は $0$。")
    st.latex(r"\frac{1}{2\pi i}\int_{c-iR}^{c+iR}F(s)e^{st}\,ds+\frac{1}{2\pi i}\int_{\text{半円}}F(s)e^{st}\,ds=\sum_{\text{内部の極}}\mathrm{Res}\left(F(s)e^{st},\,s_k\right)")
    st.markdown("あとは, 半円の積分が $0$ に近づくことを示せばよい。")
    jordan_steps()
    st.markdown("よって, $R\\to\\infty$ とすると縦線の積分だけが残り, $t>0$ で")
    st.latex(r"\boxed{\ f(t)=\sum_{k}\mathrm{Res}\left(F(s)e^{st},\,s_k\right)\ }\qquad(s_k\ \text{は}\ F(s)\ \text{のすべての特異点})")
    k = st.columns(3)
    name3 = k[0].selectbox("F(s)", list(EX), index=2, key="bw_ex3")
    ex3 = EX[name3]
    R = k[1].slider("半円の半径 R", 1.0, 60.0, 4.0, 0.5, key="bw_R")
    t0 = k[2].select_slider("時刻 t", [-2.0, -1.0, -0.5, 0.5, 1.0, 2.0, 3.0], value=1.0, key="bw_t")
    c3 = max(p.real for p, _, _ in ex3["poles"]) + 0.8
    ln, arc, tot, th = closed_parts(ex3, c3, R, t0)
    cA, cB = st.columns([2, 3])
    with cA:
        fig = go.Figure()
        z = c3 + R * np.exp(1j * th[::100])
        fig.add_trace(go.Scatter(x=np.r_[c3, z.real], y=np.r_[-R, z.imag], mode="lines", fill="toself",
                                 fillcolor="rgba(31,119,180,0.10)", line=dict(color=C4, width=3), name="半円"))
        fig.add_trace(go.Scatter(x=[c3, c3], y=[-R, R], mode="lines", line=dict(color=C1, width=3), name="縦線"))
        fig.add_trace(pole_trace([p for p, _, _ in ex3["poles"]]))
        s_plane(fig, max(1.15 * R + 1, 3))
        show(fig)
    with cB:
        st.latex(rf"F(s)={ex3['tex']},\quad c={c3:g},\quad t={t0:g}")
        rows = [("縦線の積分", ln), ("半円の積分", arc), ("合計", ln + arc), ("内部の極の留数の和" if t0 > 0 else "内部の極の留数の和(右側には極がない)", tot)]
        st.dataframe([{"項目(1/(2πi) を掛けた値)": a, "値": fmt_c(b, 5)} for a, b in rows], hide_index=True, width="stretch")
        ftrue = float(sum(np.real(r(np.array(t0))) for _, r, _ in ex3["poles"])) if t0 > 0 else 0.0
        st.write(f"正しい値は $f({t0:g})={ftrue:.5f}$。$R$ を大きくすると半円の積分が $0$ に近づき, 縦線の積分だけでこの値になる。")
    if t0 > 0 and len([1 for p, _, _ in ex3["poles"] if abs(p - c3) < R]) < len(ex3["poles"]):
        st.caption("いまの $R$ では, 半円の外に残っている極がある。")
    st.markdown("**半円の積分の大きさと見積もり**(上で選んだ $F(s)$ と $t$。どれも $\\dfrac{1}{2\\pi}$ を掛けた値)")
    st.dataframe([{"R": r_, "|F(s)| の最大値 M_R": f"{m:.2e}", "実際の大きさ": f"{a:.2e}", "長さだけの見積もり": f"{b1:.2e}", "ジョルダンの見積もり": f"{b2:.2e}"}
                  for r_, m, a, b1, b2 in arc_table(ex3, c3, t0)], hide_index=True, width="stretch")
    st.caption("分母と分子の次数の差が $1$ の $F(s)$(たとえば $\\dfrac{1}{s+1}$)では, 長さだけの見積もりは $0$ に近づかないが, ジョルダンの見積もりは $0$ に近づく。"
               "次数の差が $2$ 以上なら, 長さだけの見積もりでも足りる。")

    # ---------- 4. 計算の手順 ----------
    st.subheader("4. 計算の手順と例")
    st.markdown("| $s_k$ の種類 | $F(s)e^{st}$ の留数 |\n|---|---|\n"
                "| 1位の極 $a$ | $\\displaystyle\\lim_{s\\to a}(s-a)F(s)e^{st}=\\left[(s-a)F(s)\\right]_{s=a}\\,e^{at}$ |\n"
                "| 1位の極 $a$, $F=\\dfrac{N}{D}$ | $\\dfrac{N(a)}{D^{\\prime}(a)}\\,e^{at}$(ヘヴィサイドの展開定理と同じ) |\n"
                "| $m$ 位の極 $a$ | $\\displaystyle\\frac{1}{(m-1)!}\\lim_{s\\to a}\\frac{d^{m-1}}{ds^{m-1}}\\left\\{(s-a)^mF(s)e^{st}\\right\\}$ |\n"
                "| 共役な極 $a\\pm bi$($F$ の係数は実数) | 2つの留数は互いに共役。和は $2\\,\\mathrm{Re}\\,(\\text{片方の留数})$ |")
    tabs = st.tabs(["1位の極", "2位の極", "共役な極"])
    with tabs[0]:
        st.latex(r"F(s)=\frac{s+3}{(s+1)(s-1)}")
        st.markdown("極は $s=1$ と $s=-1$(どちらも1位)。")
        st.latex(r"\mathrm{Res}\left(F(s)e^{st},1\right)=\left[\frac{s+3}{s+1}e^{st}\right]_{s=1}=2e^{t},\qquad "
                 r"\mathrm{Res}\left(F(s)e^{st},-1\right)=\left[\frac{s+3}{s-1}e^{st}\right]_{s=-1}=-e^{-t}")
        st.latex(r"f(t)=2e^{t}-e^{-t}")
        st.caption("部分分数分解 $F(s)=\\dfrac{2}{s-1}-\\dfrac{1}{s+1}$ の係数 $2,\\ -1$ が, そのまま $F(s)$ の留数になっている。計算の中身は隠蔽法と同じ。")
    with tabs[1]:
        st.latex(r"F(s)=\frac{1}{s(s+1)^2}")
        st.markdown("極は $s=0$(1位)と $s=-1$(2位)。2位の極では, **$e^{st}$ も含めて** $s$ で微分する。")
        st.latex(r"\mathrm{Res}\left(F(s)e^{st},0\right)=\left[\frac{e^{st}}{(s+1)^2}\right]_{s=0}=1")
        st.latex(r"\mathrm{Res}\left(F(s)e^{st},-1\right)=\left[\frac{d}{ds}\,\frac{e^{st}}{s}\right]_{s=-1}"
                 r"=\left[\frac{te^{st}}{s}-\frac{e^{st}}{s^2}\right]_{s=-1}=-te^{-t}-e^{-t}")
        st.latex(r"f(t)=1-(1+t)e^{-t}")
        st.caption("$e^{st}$ を微分すると $t$ が出てくる。重根があると $te^{at}$ の項が現れる理由は, これである。")
    with tabs[2]:
        st.latex(r"F(s)=\frac{2}{(s+1)^2+4}")
        st.markdown("極は $s=-1\\pm2i$(どちらも1位)。分母の微分は $2(s+1)$ なので")
        st.latex(r"\mathrm{Res}\left(F(s)e^{st},-1+2i\right)=\left[\frac{2e^{st}}{2(s+1)}\right]_{s=-1+2i}=\frac{e^{(-1+2i)t}}{2i}")
        st.latex(r"f(t)=2\,\mathrm{Re}\,\frac{e^{(-1+2i)t}}{2i}=e^{-t}\,\mathrm{Re}\left(\frac{\cos2t+i\sin2t}{i}\right)=e^{-t}\sin2t")

    # ---------- 5. 極の位置 ----------
    st.subheader("5. 極の位置から $f(t)$ の形を読む")
    st.markdown("極 $s=\\sigma\\pm i\\omega$ は, $e^{\\sigma t}\\cos\\omega t$, $e^{\\sigma t}\\sin\\omega t$ の形の項を作る。"
                "**実部 $\\sigma$ が増減**, **虚部 $\\omega$ が振動の速さ**を決める。")
    k = st.columns(2)
    sg = k[0].slider("実部 σ", -1.5, 0.6, -0.3, 0.05, key="bw_sg")
    om = k[1].slider("虚部 ω", 0.0, 8.0, 3.0, 0.25, key="bw_om")
    tt = np.linspace(0, 8, 801)
    cA, cB = st.columns([2, 3])
    with cA:
        fig = go.Figure(pole_trace([complex(sg, om), complex(sg, -om)]))
        fig.add_vrect(x0=-9, x1=0, fillcolor="rgba(44,160,44,0.08)", line_width=0)
        s_plane(fig, 9, title="緑:左半平面(減衰する)")
        show(fig)
    with cB:
        fig = go.Figure(go.Scatter(x=tt, y=np.exp(sg * tt) * np.cos(om * tt), mode="lines", line=dict(color=C1, width=2.5), name="e^{σt} cos ωt"))
        for q in (1, -1) if om else (1,):
            fig.add_trace(go.Scatter(x=tt, y=q * np.exp(sg * tt), mode="lines", line=dict(color=GRAY, dash="dot"), name="± e^{σt}", showlegend=q == 1))
        layout(fig, xlab="t", height=380)
        show(fig)
    st.markdown("| 極の位置 | $f(t)$ の項 |\n|---|---|\n| 負の実軸 | 振動せずに減衰 |\n| 左半平面の共役な組 | 振動しながら減衰 |\n"
                "| 原点(1位) | 一定の値が残る |\n| 虚軸上の共役な組(1位) | 一定の振幅で振動し続ける |\n| 右半平面 | 発散 |\n| 2位の極 | 上の項に $t$ がかかる(虚軸上の2位の極では発散) |")
    st.caption("伝達関数の極がすべて左半平面にあれば安定, という判定(第2章 3+.)は, この表をまとめたものである。")

    # ---------- 6. 注意 ----------
    st.subheader("6. 使うときの注意")
    st.markdown("- **$F(s)\\to0$($|s|\\to\\infty$)の確認**:分母の次数が分子の次数より大きい有理関数なら大丈夫。"
                "$\\dfrac{s}{s+1}$ のように $0$ に近づかない関数は, $\\dfrac{s}{s+1}=1-\\dfrac{1}{s+1}$ と分けて, $1$ はデルタ関数 $\\delta(t)$ に戻す。\n"
                "- **$e^{-as}$ がついているとき**($a>0$):$e^{-as}e^{st}=e^{s(t-a)}$ なので, 閉じる向きは $t$ ではなく $t-a$ の符号で決まる。"
                "$t<a$ では右に閉じて $0$ になる。これが第2移動法則である。\n"
                "- **特異点が極だけとは限らない**:$\\sqrt s$ を含む関数では, 閉曲線の作り方を変える(次のページ)。")

    # ---------- 練習問題 ----------
    with st.expander("練習問題"):
        st.markdown("**問1** $F(s)=\\dfrac{1}{(s-2)(s+3)}$ にブロムウィッチ積分を使うとき, $c$ はどの範囲にとればよいか。")
        st.markdown("**問2** $F(s)=\\dfrac{2s+1}{s(s+1)}$ の逆ラプラス変換を, 留数の和で求めよ。")
        st.markdown("**問3** $F(s)=\\dfrac{s}{(s+2)^2}$ の逆ラプラス変換を, 留数で求めよ。")
        st.markdown("**問4** $F(s)=\\dfrac{e^{-3s}}{s+1}$ の逆ラプラス変換を, $t<3$ と $t>3$ に分けて求めよ。")
        if st.toggle("解答・解説を表示", key="pr_bromwich"):
            st.markdown("**答1** 特異点は $s=2,\\ -3$。すべてより右側にとるので $c>2$。")
            st.markdown("**答2** 極は $s=0$ と $s=-1$(1位)。")
            st.latex(r"\left[\frac{2s+1}{s+1}e^{st}\right]_{s=0}=1,\quad\left[\frac{2s+1}{s}e^{st}\right]_{s=-1}=e^{-t}\ \Longrightarrow\ f(t)=1+e^{-t}")
            st.markdown("**答3** $s=-2$ は2位の極。")
            st.latex(r"f(t)=\left[\frac{d}{ds}\left(se^{st}\right)\right]_{s=-2}=\left[(1+st)e^{st}\right]_{s=-2}=(1-2t)e^{-2t}")
            st.markdown("**答4** $F(s)e^{st}=\\dfrac{e^{s(t-3)}}{s+1}$。$t<3$ では右に閉じて, 特異点がないので $0$。$t>3$ では左に閉じて, $s=-1$ の留数をとる。")
            st.latex(r"f(t)=\begin{cases}0&(t<3)\\e^{-(t-3)}&(t>3)\end{cases}")

    # ---------- 歴史 ----------
    with st.expander("歴史"):
        st.markdown("- 19世紀の終わりに, ヘヴィサイド(O. Heaviside)は $\\dfrac{d}{dt}$ を文字のように扱う**演算子法**で, 電信線の問題などを解いた。"
                    "答えは正しくても, 計算の根拠がはっきりしない部分があった。\n"
                    "- 1916年, イギリスのブロムウィッチ(T. J. I'A. Bromwich)は, ヘヴィサイドの演算子を**複素平面の積分**として表し, 演算子法に数学的な根拠を与えた。"
                    "同じ年に, ドイツのワグナー(K. W. Wagner)も複素積分による説明を発表している。\n"
                    "- その後, カーソン(J. R. Carson)やデーチ(G. Doetsch)らの研究を経て, 演算子法はラプラス変換の理論として整理された。")
        st.caption("リュッツェン(1979)の歴史研究による。")

    refs([("Bromwich Integral — Wolfram MathWorld", "https://mathworld.wolfram.com/BromwichIntegral.html", "反転公式の定義(英語)。"),
          ("The Inverse Laplace Transform — Mathematics LibreTexts",
           "https://math.libretexts.org/Bookshelves/Differential_Equations/Introduction_to_Partial_Differential_Equations_(Herman)/09:_Transform_Techniques_in_Physics/9.10:_The_Inverse_Laplace_Transform",
           "フーリエ変換から反転公式を導く説明(英語)。")])
    page_refs([("oshita1983", "第2章:反転公式と留数による逆変換の演習。"), ("yano1996", "第3章 §2:ラプラス逆変換公式。"),
               ("schiff1999", "複素積分による逆変換(英語)。"), ("bromwich1916", "ヘヴィサイドの演算子を複素積分で表した原論文。"),
               ("wagner1916", "同じ年に発表された, 複素積分による演算子法の説明。"), ("lutzen1979", "演算子法とその基礎づけの歴史。")])


# ============================================================
# 2. 分岐点・無限個の極
# ============================================================
def keyhole(F_up, F_lo, F, t, c, R, eps, n=40001):
    """負の実軸に切り込みを入れた閉曲線の5つの部分の積分(1/2πi を掛けた値)。
    F_up, F_lo:s = −r の上側・下側での F の値(r の関数)"""
    y1 = np.sqrt(R * R - c * c)
    w = np.linspace(-y1, y1, n)
    s = c + 1j * w
    br = trapz(F(s) * np.exp(s * t), w) * 1j
    ph = np.arccos(c / R)
    arcs = 0
    for a, b in ((ph, PI), (-PI, -ph)):
        th = np.linspace(a, b, n)
        z = R * np.exp(1j * th)
        arcs = arcs + trapz(F(z) * np.exp(z * t) * 1j * z, th)
    u = np.linspace(np.log(eps), np.log(R), n)          # r = e^u
    r = np.exp(u)
    up = trapz(F_up(r) * np.exp(-r * t) * r, u)         # r:R → ε, ds = −dr なので ∫_ε^R F dr
    lo = -trapz(F_lo(r) * np.exp(-r * t) * r, u)
    th = np.linspace(PI, -PI, n)
    z = eps * np.exp(1j * th)
    # 端(θ = ±π)は切り込みの上下の値になるように, 平方根を角から直接計算する
    sm = trapz(F(z, th) * np.exp(z * t) * 1j * z, th)
    return [q / (2j * PI) for q in (br, arcs, up + lo, sm)]


def sqrt_pol(s, th=None):
    return np.sqrt(s) if th is None else np.sqrt(np.abs(s)) * np.exp(1j * th / 2)


BR = {
    "1/√s": dict(tex=r"\frac{1}{\sqrt s}", F=lambda s, th=None: 1 / sqrt_pol(s, th),
                 up=lambda r: 1 / (1j * np.sqrt(r)), lo=lambda r: 1 / (-1j * np.sqrt(r)),
                 f=lambda t: 1 / np.sqrt(PI * t), ftex=r"\frac{1}{\sqrt{\pi t}}"),
    "e^{−√s}/s": dict(tex=r"\frac{e^{-\sqrt s}}{s}", F=lambda s, th=None: np.exp(-sqrt_pol(s, th)) / s,
                      up=lambda r: np.exp(-1j * np.sqrt(r)) / (-r), lo=lambda r: np.exp(1j * np.sqrt(r)) / (-r),
                      f=lambda t: erfc(1 / (2 * np.sqrt(t))), ftex=r"\mathrm{erfc}\left(\frac{1}{2\sqrt t}\right)"),
}


def square(t):
    return np.where(np.mod(t, 2) < 1, 1.0, -1.0)


def square_series(t, N, tau=0.0):
    """tanh(s/2)/(s(τs+1)) の虚軸上の極 ±(2n−1)πi(n = 1..N)の留数の和"""
    out = np.zeros_like(t)
    for n in range(1, N + 1):
        w = (2 * n - 1) * PI
        out += 2 * np.real(2 / (1j * w * (1 + 1j * w * tau)) * np.exp(1j * w * t))
    return out


def rc_exact(t, tau):
    """τy' + y = 方形波, y(0) = 0 の解を, 区間ごとに解いてつないだもの"""
    y = np.zeros_like(t)
    y0, k = 0.0, 0
    while k <= t.max() + 1:
        r = 1.0 if k % 2 == 0 else -1.0
        m = (t >= k) & (t <= k + 1)
        y[m] = r + (y0 - r) * np.exp(-(t[m] - k) / tau)
        y0 = r + (y0 - r) * np.exp(-1 / tau)
        k += 1
    return y


def talbot(F, t, M):
    """固定タルボット法(Abate–Valkó 2004)"""
    r = 2 * M / (5 * t)
    th = np.arange(1, M) * PI / M
    cot = 1 / np.tan(th)
    s = r * th * (cot + 1j)
    sig = th + (th * cot - 1) * cot
    tot = 0.5 * np.real(np.exp(r * t) * F(r + 0j)) + np.sum(np.real(np.exp(t * s) * F(s) * (1 + 1j * sig)))
    return r / M * tot


TB = {
    "1/(s+1) → e^{−t}": (lambda s: 1 / (s + 1), lambda t: np.exp(-t)),
    "1/(s²+1) → sin t": (lambda s: 1 / (s * s + 1), np.sin),
    "1/√s → 1/√(πt)": (lambda s: 1 / np.sqrt(s), lambda t: 1 / np.sqrt(PI * t)),
    "e^{−√s}/s → erfc(1/(2√t))": (lambda s: np.exp(-np.sqrt(s)) / s, lambda t: erfc(1 / (2 * np.sqrt(t)))),
    "tanh(s/2)/s → 方形波(うまくいかない例)": (lambda s: np.tanh(s / 2) / s, square),
}

DAY = 86400.0
MATS = {
    "機械:鋼(炭素 1 %)の部材に熱が伝わる": dict(D=1.17e-5, L=0.2, lu="cm", ls=100, T=[10, 60, 300, 1200], tu="秒", ts=1.0, x="表面からの深さ", y="温度の上昇(表面を 1)",
                                    note="表面を急に一定の温度に保ったときの, 内部の温度。熱拡散率は $\\kappa\\approx1.2\\times10^{-5}\\ \\mathrm{m^2/s}$ とした。"),
    "電気電子:海底電信ケーブルを伝わる電圧": dict(D=1.0e12, L=3.0e6, lu="km", ls=1e-3, T=[0.5, 1, 3, 10], tu="秒", ts=1.0, x="送信側からの距離", y="電圧(送信側を 1)",
                                 note="インダクタンスと漏れを無視すると, 電圧は $v_{xx}=RC\\,v_t$ をみたす($R,\\ C$:長さあたりの抵抗と静電容量)。"
                                      "$\\dfrac{1}{RC}=10^{12}\\ \\mathrm{m^2/s}$ の場合。1854年, トムソン(後のケルヴィン卿)は熱伝導との類似からこの解を求め, "
                                      "信号の遅れが**距離の2乗**に比例することを示した。"),
    "化学:動かない水に溶けていく物質の拡散": dict(D=1.0e-9, L=0.02, lu="mm", ls=1000, T=[1800, 3600, 6 * 3600, DAY], tu="時間", ts=1 / 3600, x="界面からの距離", y="濃度(界面を 1)",
                                 note="界面の濃度が一定で, 水の流れがないとき。水中の小さな分子やイオンの拡散係数の目安 $D=10^{-9}\\ \\mathrm{m^2/s}$ を使った。"),
    "都市:コンクリートにしみ込む塩化物イオン": dict(D=1.0e-12, L=0.15, lu="cm", ls=100, T=[5 * 365 * DAY, 10 * 365 * DAY, 30 * 365 * DAY, 100 * 365 * DAY], tu="年", ts=1 / (365 * DAY),
                                  x="表面からの深さ", y="濃度(表面を 1)",
                                  note="塩害で鉄筋がさびるまでの年数を見積もるときに使う式(フィックの第2法則)。見かけの拡散係数はコンクリートによって大きく違い, "
                                       "$10^{-13}$〜$10^{-11}\\ \\mathrm{m^2/s}$ 程度とされる。ここでは $D=10^{-12}\\ \\mathrm{m^2/s}$ とした。"),
}


def tab_branch():
    st.info("$\\sqrt s$ を含む関数や, 極が無限個ある関数でも, ブロムウィッチ積分から逆変換を求められる。"
            "前者からは熱伝導や拡散の解に出てくる**誤差関数**が, 後者からは**フーリエ級数**が現れる。")

    # ---------- 1. 1/√s ----------
    st.subheader("1. 分岐点がある場合:切り込みを入れた積分路")
    st.markdown("$\\sqrt s$ は, 原点のまわりを1周すると符号が変わる。そこで負の実軸に切り込みを入れ, $-\\pi<\\arg s<\\pi$ の範囲で考える。"
                "閉曲線は切り込みを横切れないので, 切り込みの上側と下側, 原点のまわりの小さな円を通る形(**鍵穴形**)にする。")
    st.markdown("**例** $F(s)=\\dfrac{1}{\\sqrt s}$。閉曲線の内部に特異点はないので, 積分の合計は $0$ である。各部分を調べる。")
    st.markdown("- **大きな円弧**(半径 $R$):円弧の上で $|F(s)|=\\dfrac{1}{\\sqrt R}\\to0$。虚軸より左の部分は, ジョルダンの補題(発展1の 3.)と同じ計算で $0$ に近づく。"
                "虚軸と縦線の間に残る上下の短い弧は, 長さがそれぞれ $\\dfrac{\\pi c}{2}$ 以下で伸びず, そこでは $|e^{st}|\\le e^{ct}$ なので, やはり $0$ に近づく($t>0$)。\n"
                "- **小さな円**(半径 $\\varepsilon$):長さ $2\\pi\\varepsilon$, 大きさ $\\dfrac{1}{\\sqrt\\varepsilon}$ 程度なので, $0$ に近づく。\n"
                "- **切り込みの上側**:$s=re^{i\\pi}=-r$, $\\sqrt s=i\\sqrt r$, $ds=-dr$, $r$ は $\\infty\\to0$。\n"
                "- **切り込みの下側**:$s=re^{-i\\pi}=-r$, $\\sqrt s=-i\\sqrt r$, $ds=-dr$, $r$ は $0\\to\\infty$。")
    st.latex(r"\text{上側}:\int_\infty^0\frac{e^{-rt}}{i\sqrt r}(-dr)=\frac1i\int_0^\infty\frac{e^{-rt}}{\sqrt r}\,dr,\qquad"
             r"\text{下側}:\int_0^\infty\frac{e^{-rt}}{-i\sqrt r}(-dr)=\frac1i\int_0^\infty\frac{e^{-rt}}{\sqrt r}\,dr")
    st.markdown("上側と下側は, 打ち消し合わずに加わる。合計が $0$ なので, 縦線の積分は")
    st.latex(r"\int_{c-i\infty}^{c+i\infty}F(s)e^{st}\,ds=-\frac2i\int_0^\infty\frac{e^{-rt}}{\sqrt r}\,dr=2i\int_0^\infty\frac{e^{-rt}}{\sqrt r}\,dr")
    st.markdown("$2\\pi i$ で割り, $rt=u$ と置いてガンマ関数 $\\Gamma\\left(\\frac12\\right)=\\sqrt\\pi$ を使うと")
    st.latex(r"f(t)=\frac1\pi\int_0^\infty\frac{e^{-rt}}{\sqrt r}\,dr=\frac{1}{\pi\sqrt t}\,\Gamma\left(\frac12\right)=\frac{1}{\sqrt{\pi t}}")
    st.markdown("**数値で確かめる**")
    k = st.columns(4)
    bn = k[0].selectbox("F(s)", list(BR), key="bb_F")
    B = BR[bn]
    tb = k[1].select_slider("時刻 t", [0.25, 0.5, 1.0, 2.0, 4.0], value=1.0, key="bb_t")
    R = k[2].select_slider("大きな円弧の半径 R", [3, 5, 10, 30, 100, 300], value=10, key="bb_R")
    eps = k[3].select_slider("小さな円の半径 ε", [1.0, 0.3, 0.1, 0.01, 0.001, 0.0001], value=0.1, key="bb_e")
    br, arcs, cut, sm = keyhole(B["up"], B["lo"], B["F"], tb, min(1.0, 1 / tb), float(R), eps)
    cA, cB = st.columns([2, 3])
    with cA:
        # 図は形がわかるように, 切り込みの幅と小さな円を大きめにかく
        ph, d = np.arccos(1 / 4), 0.22
        a1 = np.linspace(ph, PI - np.arcsin(d / 4), 80)
        a2 = np.linspace(PI - np.arcsin(d / 0.6), -PI + np.arcsin(d / 0.6), 60)
        z1, z2 = 4 * np.exp(1j * a1), 0.6 * np.exp(1j * a2)
        fig = go.Figure(go.Scatter(x=[1, 1], y=[-4 * np.sin(ph), 4 * np.sin(ph)], mode="lines", line=dict(color=C1, width=3), name="縦線"))
        fig.add_trace(go.Scatter(x=np.r_[z1.real, [None], z1.real], y=np.r_[z1.imag, [None], -z1.imag], mode="lines", line=dict(color=C4, width=3), name="大きな円弧"))
        fig.add_trace(go.Scatter(x=[z1[-1].real, z2[0].real, None, z2[-1].real, z1[-1].real], y=[d, d, None, -d, -d], mode="lines",
                                 line=dict(color=C3, width=3), name="切り込みの上下"))
        fig.add_trace(go.Scatter(x=z2.real, y=z2.imag, mode="lines", line=dict(color=C2, width=3), name="小さな円"))
        s_plane(fig, 4.6, title="積分路の形(模式図)", height=420)
        show(fig)
    with cB:
        st.latex(rf"F(s)={B['tex']},\qquad f(t)={B['ftex']}")
        rows = [("縦線", br), ("大きな円弧", arcs), ("切り込みの上下", cut), ("小さな円", sm), ("合計", br + arcs + cut + sm)]
        st.dataframe([{"部分(1/(2πi) を掛けた値)": a, "積分の値": fmt_c(b, 5)} for a, b in rows], hide_index=True, width="stretch")
        st.write(f"正しい値は $f({tb:g})={float(B['f'](tb)):.5f}$。合計はいつも $0$ で, $R\\to\\infty$, $\\varepsilon\\to0$ のとき縦線の積分がこの値になる。")
        if bn != "1/√s":
            st.caption("この関数は原点で $\\dfrac1s$ のように大きくなるので, 小さな円の積分は $0$ ではなく $-1$ に近づく。")

    # ---------- 2. erfc ----------
    st.subheader("2. 誤差関数が現れる例:半無限の棒の熱伝導")
    st.markdown("長い棒の端 $x=0$ を, 時刻 $0$ から急に温度 $u_0$ に保つ。初めの温度は $0$ とする。")
    st.latex(r"\frac{\partial u}{\partial t}=\kappa\frac{\partial^2u}{\partial x^2}\ (x>0),\qquad u(0,t)=u_0,\quad u(x,0)=0,\quad u(x,t)\to0\ (x\to\infty)")
    st.markdown("**手順1** $t$ についてラプラス変換し, $U(x,s)=\\mathcal L[u]$ と置くと, $x$ の常微分方程式になる。")
    st.latex(r"sU=\kappa\frac{d^2U}{dx^2},\quad U(0,s)=\frac{u_0}{s}\ \Longrightarrow\ U(x,s)=\frac{u_0}{s}\,e^{-x\sqrt{s/\kappa}}\quad(x\to\infty\ \text{で大きくなる解は捨てる})")
    st.markdown("**手順2** $a=\\dfrac{x}{\\sqrt\\kappa}$ と置き, $F(s)=\\dfrac{e^{-a\\sqrt s}}{s}$ を逆変換する。鍵穴形の積分路で, "
                "切り込みの上下は $2i\\displaystyle\\int_0^\\infty\\frac{e^{-rt}\\sin a\\sqrt r}{r}\\,dr$, 小さな円は $-2\\pi i$ に近づく。合計が $0$ なので")
    st.latex(r"f(t)=1-\frac1\pi\int_0^\infty\frac{e^{-rt}\sin a\sqrt r}{r}\,dr")
    with st.expander("この積分を誤差関数に直す"):
        st.markdown("$r=v^2$ と置き, 積分を $J(a)$ とする。$a$ で微分すると, よく知られたガウス型の積分になる。")
        st.latex(r"J(a)=\frac2\pi\int_0^\infty\frac{e^{-v^2t}\sin av}{v}\,dv,\qquad J'(a)=\frac2\pi\int_0^\infty e^{-v^2t}\cos av\,dv=\frac{1}{\sqrt{\pi t}}\,e^{-a^2/(4t)}")
        st.markdown("$J(0)=0$ なので, $0$ から $a$ まで積分し, $y=\\dfrac{a^{\\prime}}{2\\sqrt t}$($a^{\\prime}$ は積分変数)と置くと")
        st.latex(r"J(a)=\int_0^a\frac{e^{-a'^2/(4t)}}{\sqrt{\pi t}}\,da'=\frac{2}{\sqrt\pi}\int_0^{a/(2\sqrt t)}e^{-y^2}\,dy=\mathrm{erf}\left(\frac{a}{2\sqrt t}\right)")
    st.latex(r"\mathcal L^{-1}\left[\frac{e^{-a\sqrt s}}{s}\right]=1-\mathrm{erf}\left(\frac{a}{2\sqrt t}\right)=\mathrm{erfc}\left(\frac{a}{2\sqrt t}\right)"
             r"\ \Longrightarrow\ \boxed{\ u(x,t)=u_0\,\mathrm{erfc}\left(\frac{x}{2\sqrt{\kappa t}}\right)\ }")
    st.caption("$\\mathrm{erf}(z)=\\dfrac{2}{\\sqrt\\pi}\\displaystyle\\int_0^ze^{-y^2}dy$ が誤差関数, $\\mathrm{erfc}(z)=1-\\mathrm{erf}(z)$ が相補誤差関数。")
    st.markdown("**同じ式が, 4つの学科のどれにも出てくる**")
    mn = st.radio("例", list(MATS), key="bb_mat")
    M = MATS[mn]
    st.markdown(M["note"])
    x = np.linspace(0, M["L"], 301)
    fig = go.Figure()
    for T, col in zip(M["T"], (C1, C3, C4, C2)):
        fig.add_trace(go.Scatter(x=x * M["ls"], y=erfc(x / (2 * np.sqrt(M["D"] * T))), mode="lines", line=dict(color=col, width=2.5), name=f"{T * M['ts']:.4g} {M['tu']}後"))
    fig.add_hline(y=0.5, line=dict(color=GRAY, dash="dot"))
    layout(fig, xlab=f"{M['x']}({M['lu']})", ylab=M["y"], height=360, yrange=(0, 1.02))
    show(fig)
    xs = st.slider(f"位置 x({M['lu']})", 0.0, float(M["L"] * M["ls"]), float(M["L"] * M["ls"] / 4), float(M["L"] * M["ls"] / 40), key=f"bb_x_{mn[:2]}")
    xm = xs / M["ls"]
    t50 = xm ** 2 / (4 * 0.476936 ** 2 * M["D"]) * M["ts"]
    unit = {"秒": r"\ \text{秒}", "時間": r"\ \text{時間}", "年": r"\ \text{年}"}[M["tu"]]
    lunit = rf"\ \mathrm{{{M['lu']}}}"
    st.write(f"$x={xs:.4g}{lunit}$ で端の値の半分になるのは, $t={t50:.3g}{unit}$ のとき。")
    st.caption("$\\mathrm{erfc}(z)=\\dfrac12$ となるのは $z\\approx0.477$ なので, $t\\approx1.10\\,\\dfrac{x^2}{\\kappa}$。距離が $2$ 倍になると, かかる時間は $4$ 倍になる。"
               "物性値は計算例のための目安で, 実際の値は材料や条件によって変わる。")

    # ---------- 3. 無限個の極 ----------
    st.subheader("3. 極が無限個ある場合:フーリエ級数が現れる")
    st.markdown("$0<t<1$ で $1$, $1<t<2$ で $-1$ を繰り返す周期 $2$ の**方形波** $r(t)$ のラプラス変換は")
    st.latex(r"R(s)=\frac{1}{1-e^{-2s}}\int_0^2r(t)e^{-st}\,dt=\frac{(1-e^{-s})^2}{s(1-e^{-2s})}=\frac1s\cdot\frac{1-e^{-s}}{1+e^{-s}}=\frac1s\tanh\frac s2")
    hyperbolic.note(complex_=True)
    st.markdown("極は $\\cosh\\dfrac s2=0$, つまり $s=\\pm\\omega_n i$, $\\omega_n=(2n-1)\\pi\\ (n=1,2,\\dots)$ で, 虚軸上に無限個並ぶ"
                "($s=0$ では $\\tanh\\frac s2\\approx\\frac s2$ なので, 極にならない)。分母の微分から")
    st.latex(r"\mathrm{Res}\left(R(s)e^{st},\,\omega_ni\right)=\left[\frac{\sinh\frac s2}{s\cdot\frac12\sinh\frac s2}\,e^{st}\right]_{s=\omega_ni}=\frac{2}{\omega_ni}\,e^{i\omega_nt}")
    st.markdown("$s=-\\omega_ni$ の留数はその共役なので, 2つの和は $\\dfrac{4}{\\omega_n}\\sin\\omega_nt$。すべて加えると, **方形波のフーリエ級数**になる。")
    st.latex(r"r(t)=\frac4\pi\left(\sin\pi t+\frac13\sin3\pi t+\frac15\sin5\pi t+\cdots\right)")
    st.markdown("**RC 回路に方形波を加える**(電気電子)  時定数 $\\tau=RC$ の回路の出力 $y$ は $\\tau y'+y=r(t)$, $y(0)=0$ をみたすので")
    st.latex(r"Y(s)=\frac{1}{\tau s+1}\cdot\frac1s\tanh\frac s2")
    st.markdown("極は「回路の極」$s=-\\dfrac1\\tau$ と「入力の極」$s=\\pm\\omega_ni$ の2種類。前者の留数が**過渡応答**, 後者の留数の和が**定常応答**になる。")
    st.latex(r"y(t)=\underbrace{\tanh\left(\frac{1}{2\tau}\right)e^{-t/\tau}}_{\text{過渡応答}}+\underbrace{\sum_{n=1}^{\infty}2\,\mathrm{Re}\left[\frac{2e^{i\omega_nt}}{i\omega_n(1+i\omega_n\tau)}\right]}_{\text{定常応答(周期 }2)}")
    k = st.columns(2)
    tau = k[0].slider("時定数 τ", 0.1, 3.0, 1.0, 0.1, key="bb_tau")
    N = k[1].slider("使う極の組の数 N", 1, 40, 3, key="bb_N")
    t = np.linspace(0, 8, 1601)
    trans = np.tanh(1 / (2 * tau)) * np.exp(-t / tau)
    cA, cB = st.columns([2, 3])
    with cA:
        pi_ = [complex(0, s * (2 * n - 1) * PI) for n in range(1, 41) for s in (1, -1)]
        fig = go.Figure(pole_trace([p for p in pi_ if abs(p) <= (2 * N - 1) * PI + 1], "使う極(入力)", C1))
        fig.add_trace(pole_trace([p for p in pi_ if abs(p) > (2 * N - 1) * PI + 1], "使わない極(入力)", "#cccccc"))
        fig.add_trace(pole_trace([complex(-1 / tau, 0)], "回路の極"))
        fig.add_hline(y=0, line=dict(color=GRAY, width=1))
        layout(fig, height=420, xlab="Re s", ylab="Im s", xrange=(-11, 3), yrange=(-60, 60))
        show(fig)
    with cB:
        fig = go.Figure(go.Scatter(x=t, y=square(t), mode="lines", line=dict(color="#cccccc", width=2), name="入力 r(t)"))
        fig.add_trace(go.Scatter(x=t, y=rc_exact(t, tau), mode="lines", line=dict(color=GRAY, width=5), name="正しい y(t)"))
        fig.add_trace(go.Scatter(x=t, y=trans + square_series(t, N, tau), mode="lines", line=dict(color=C1, width=2), name="留数の和"))
        fig.add_trace(go.Scatter(x=t, y=trans, mode="lines", line=dict(color=C2, dash="dash"), name="過渡応答"))
        layout(fig, xlab="t", height=420, yrange=(-1.4, 1.4))
        show(fig)
    st.caption("$y$ では留数が $\\dfrac{1}{\\omega_n^2}$ の速さで小さくなるので, 少ない極でもよく合う。"
               "半円の半径は, 極を通らないように, となり合う極の中間をとって大きくしていく。")

    # ---------- 4. 数値逆変換 ----------
    st.subheader("4. 数値的に逆変換する")
    st.markdown("留数が求めにくいときは, ブロムウィッチ積分を数値計算する方法がある。縦線のままだと $e^{st}$ が振動して収束が遅いので, "
                "**タルボット法**では, 積分路を左に曲げて $e^{st}$ が急に小さくなるようにする(曲げる途中で特異点を横切らなければ, 値は変わらない)。"
                "次は, アバテとヴァルコ(2004)の固定タルボット法である。")
    st.latex(r"s(\theta)=r\theta(\cot\theta+i)\quad(-\pi<\theta<\pi),\qquad r=\frac{2M}{5t}")
    st.code("import numpy as np\n\n"
            "def talbot(F, t, M=16):\n"
            "    r = 2 * M / (5 * t)\n"
            "    th = np.arange(1, M) * np.pi / M\n"
            "    cot = 1 / np.tan(th)\n"
            "    s = r * th * (cot + 1j)\n"
            "    sig = th + (th * cot - 1) * cot\n"
            "    total = 0.5 * np.real(np.exp(r * t) * F(r + 0j))\n"
            "    total += np.sum(np.real(np.exp(t * s) * F(s) * (1 + 1j * sig)))\n"
            "    return r / M * total\n\n"
            "print(talbot(lambda s: 1 / np.sqrt(s), 1.0))   # 1/√π = 0.5641895...", language="python")
    k = st.columns(3)
    fn = k[0].selectbox("F(s)", list(TB), index=2, key="bb_tb")
    tt = k[1].select_slider("時刻 t", [0.3, 0.7, 1.3, 2.4, 5.6], value=1.3, key="bb_tt")
    Mv = k[2].slider("計算する点の数 M", 4, 40, 12, key="bb_M")
    F, f = TB[fn]
    Ms = np.arange(4, 41)
    fv = float(f(np.array(tt)))
    with np.errstate(over="ignore", invalid="ignore"):
        err = np.array([abs(talbot(F, tt, int(m)) - fv) for m in Ms])
        v = talbot(F, tt, Mv)
    cA, cB = st.columns(2)
    with cA:
        r = 2 * Mv / (5 * tt)
        th = np.linspace(-0.93 * PI, 0.93 * PI, 400)
        th = th[np.abs(th) > 1e-6]
        z = r * th * (1 / np.tan(th) + 1j)
        fig = go.Figure(go.Scatter(x=z.real, y=z.imag, mode="lines", line=dict(color=C1, width=2.5), name="タルボットの積分路"))
        tk = np.arange(1, Mv) * PI / Mv
        zk = np.r_[r, r * tk * (1 / np.tan(tk) + 1j)]
        fig.add_trace(go.Scatter(x=zk.real, y=zk.imag, mode="markers", marker=dict(color=C2, size=7), name="計算する点(上半分)"))
        s_plane(fig, 3.2 * r, height=360)
        show(fig)
    with cB:
        fig = go.Figure(go.Scatter(x=Ms, y=np.maximum(err, 1e-17), mode="lines+markers", line=dict(color=C2), name="誤差"))
        fig.add_vline(x=Mv, line=dict(color=GRAY, dash="dot"))
        layout(fig, xlab="M", ylab="誤差", height=360, legend=False)
        fig.update_yaxes(type="log")
        show(fig)
    st.write(f"計算値 $\\mathbf{{{v:.10f}}}$, 正しい値 $\\mathbf{{{fv:.10f}}}$, 誤差 $\\mathbf{{{abs(v - fv):.1e}}}$。".replace("e-0", "e-").replace("e+0", "e+"))
    st.caption("$M$ を増やすと誤差は急に小さくなるが, 倍精度の計算では, 大きすぎる $M$ では丸め誤差($e^{rt}=e^{2M/5}$ 倍に拡大される)のために増え始める。"
               "方形波のように, 虚軸上の遠くまで極がある関数では, 極が積分路の外に残るので使えない。")

    # ---------- 練習問題 ----------
    with st.expander("練習問題"):
        st.markdown("**問1** $\\mathcal L^{-1}\\left[\\dfrac{1}{\\sqrt{s+2}}\\right]$ を求めよ。")
        st.markdown("**問2** $\\mathcal L^{-1}\\left[\\dfrac{1}{s\\sqrt s}\\right]$ を, $\\dfrac1s$ を掛けることが積分に当たることを使って求めよ。")
        st.markdown("**問3** 半無限の棒($\\kappa=4$)の端を温度 $u_0=100$ に保つ。初めの温度が $0$ のとき, $u(x,t)$ を求めよ。")
        st.markdown("**問4** $F(s)=\\dfrac{1}{s\\cosh s}$ の極をすべて求め, $s=0$ と $s=\\pm\\dfrac{\\pi i}{2}$ における $F(s)e^{st}$ の留数の和を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_branch"):
            st.markdown("**答1** 第1移動法則より")
            st.latex(r"f(t)=\frac{e^{-2t}}{\sqrt{\pi t}}")
            st.markdown("**答2**")
            st.latex(r"f(t)=\int_0^t\frac{du}{\sqrt{\pi u}}=\frac{2\sqrt t}{\sqrt\pi}=2\sqrt{\frac t\pi}")
            st.markdown("**答3** $2\\sqrt{\\kappa t}=4\\sqrt t$ より")
            st.latex(r"u(x,t)=100\,\mathrm{erfc}\left(\frac{x}{4\sqrt t}\right)")
            st.markdown("**答4** $\\cosh s=0$ より, 極は $s=0$ と $s=\\pm\\dfrac{(2n-1)\\pi i}{2}\\ (n=1,2,\\dots)$。すべて1位である。"
                        "$s=0$ の留数は $\\dfrac{1}{\\cosh0}=1$。$s=\\dfrac{\\pi i}{2}$ では $\\sinh\\dfrac{\\pi i}{2}=i$ なので")
            st.latex(r"\frac{e^{st}}{s\sinh s}\bigg|_{s=\pi i/2}=\frac{e^{i\pi t/2}}{\frac{\pi i}{2}\cdot i}=-\frac2\pi e^{i\pi t/2}"
                     r"\ \Longrightarrow\ 1-\frac4\pi\cos\frac{\pi t}{2}")

    refs([("Law of squares — Wikipedia", "https://en.wikipedia.org/wiki/Law_of_squares", "海底電信ケーブルの信号の遅れと, トムソンの「2乗の法則」(英語)。"),
          ("都市高速道路のコンクリート橋脚における塩化物イオンの拡散予測(コンクリート工学年次論文集)", "https://www.data.jci-net.or.jp/data_pdf/30/030-01-3283.pdf",
           "誤差関数の式を, 実際の橋脚の調査データに当てはめた研究。"),
          ("Thermal diffusivity — Wikipedia", "https://en.wikipedia.org/wiki/Thermal_diffusivity", "いろいろな材料の熱拡散率の表(英語)。")])
    page_refs([("schiff1999", "分岐点がある場合の逆変換と, 熱伝導方程式への応用(英語)。"), ("oshita1983", "第2章:反転公式の演習。"),
               ("talbot1979", "積分路を曲げる数値逆変換の原論文。"), ("abate2004", "固定タルボット法の計算式。")])
