"""⑦ 特殊関数:ガンマ関数/ベータ関数/ガンマ関数とベータ関数の関係"""
import math

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from common import C1, C2, C3, C4, GRAY, fold, layout, show, trapz


def _fr(P, Q):
    """B(P, Q)(P, Q は正の整数)の既約分数"""
    from fractions import Fraction
    return Fraction(math.factorial(P - 1) * math.factorial(Q - 1), math.factorial(P + Q - 1))

PI = np.pi


def gamma_num(x, n=40001):
    """Γ(x)=∫_0^∞ t^{x-1} e^{-t} dt を t = e^s で数値積分(x > 0)"""
    s = np.linspace(-60 / max(x, 0.05), np.log(80 + 4 * x), n)
    t = np.exp(s)
    return float(trapz(np.exp(x * s - t), s))


def beta_num(p, q, n=40001):
    """B(p,q)=∫_0^1 t^{p-1}(1-t)^{q-1} dt を [0,1/2], [1/2,1] に分けて数値積分"""
    def half(a, b):  # ∫_0^{1/2} t^{a-1}(1-t)^{b-1} dt
        s = np.linspace(-60 / max(a, 0.05), np.log(0.5), n)
        t = np.exp(s)
        return trapz(t ** a * (1 - t) ** (b - 1), s)
    return float(half(p, q) + half(q, p))


def beta_exact(p, q):
    return math.exp(math.lgamma(p) + math.lgamma(q) - math.lgamma(p + q))


def gamma_signed(x):
    """負の非整数でも使える Γ(x)(極では nan)"""
    if x <= 0 and abs(x - round(x)) < 1e-9:
        return np.nan
    return math.gamma(x)


# ============================================================
# 1. ガンマ関数
# ============================================================
def tab_gamma():
    st.info("階乗 $n!$ を, 整数でない数にまで広げた関数。積分で定義され, 確率・統計(ガンマ分布, カイ2乗分布)や"
            "物理のいろいろな公式に現れる。")
    st.subheader("定義")
    st.latex(r"\Gamma(x)=\int_0^{\infty}t^{x-1}e^{-t}\,dt\qquad(x>0)")
    st.markdown("$t\\to\\infty$ では $e^{-t}$ が速く $0$ に近づき, $t\\to0$ では $x>0$ なら $t^{x-1}$ が積分可能なので, "
                "広義積分が収束する。")

    x = st.slider("x", 0.2, 6.0, 2.5, 0.05, key="sg_x")
    t = np.linspace(1e-4, 15, 1500)
    y = t ** (x - 1) * np.exp(-t)
    val = gamma_num(x)
    cA, cB = st.columns(2)
    with cA:
        fig = go.Figure(go.Scatter(x=t, y=np.minimum(y, 6), mode="lines", fill="tozeroy", line=dict(color=C1),
                                   name="t^{x−1} e^{−t}"))
        layout(fig, title=f"被積分関数(塗りつぶしの面積 = Γ({x:g}))", xlab="t", height=360, legend=False,
               yrange=(0, min(max(y.max(), 0.3) * 1.15, 6)))
        show(fig)
        m1, m2 = st.columns(2)
        m1.metric("数値積分", f"{val:.6f}")
        m2.metric(r"$\Gamma(x)$(math.gamma)", f"{math.gamma(x):.6f}")
        st.caption("被積分関数のピークは $t=x-1$ にある($x>1$ のとき)。")
    with cB:
        xs = np.linspace(-4.5, 5.2, 3000)
        g = np.array([gamma_signed(v) for v in xs])
        g[np.abs(g) > 12] = np.nan
        fig = go.Figure(go.Scatter(x=xs, y=g, mode="lines", line=dict(color=C1, width=2.5), name="Γ(x)"))
        ns = np.arange(1, 6)
        fig.add_trace(go.Scatter(x=ns, y=[math.factorial(n - 1) for n in ns], mode="markers+text",
                                 text=[f"{n - 1}!" for n in ns], textposition="top left",
                                 marker=dict(color=C2, size=9), name="Γ(n) = (n−1)!"))
        fig.add_trace(go.Scatter(x=[0.5], y=[math.sqrt(PI)], mode="markers+text", text=["√π"], textposition="top right",
                                 marker=dict(color=C3, size=10, symbol="star"), name="Γ(1/2) = √π"))
        fig.add_trace(go.Scatter(x=[x], y=[math.gamma(x)], mode="markers", marker=dict(color="black", size=9),
                                 name="いまの x"))
        for k in range(0, 5):
            fig.add_vline(x=-k, line=dict(color=GRAY, dash="dot", width=1))
        layout(fig, title="Γ(x) のグラフ(0, −1, −2, … は極)", xlab="x", height=420, yrange=(-8, 12))
        show(fig)

    st.subheader("性質")
    st.latex(r"\Gamma(x+1)=x\,\Gamma(x),\qquad \Gamma(1)=1,\qquad \Gamma(n+1)=n!\quad(n=0,1,2,\ldots),\qquad "
             r"\Gamma\!\left(\tfrac12\right)=\sqrt\pi")
    with st.expander("漸化式 Γ(x+1) = xΓ(x) の導き方(部分積分)"):
        st.latex(r"\Gamma(x+1)=\int_0^\infty t^{x}e^{-t}dt=\Big[-t^xe^{-t}\Big]_0^\infty+x\int_0^\infty t^{x-1}e^{-t}dt=x\,\Gamma(x)")
        st.write("$\\Gamma(1)=\\int_0^\\infty e^{-t}dt=1$ と合わせると, $\\Gamma(n+1)=n\\Gamma(n)=\\cdots=n!$。")
        st.write("負の数へは $\\Gamma(x)=\\dfrac{\\Gamma(x+1)}{x}$ で延長する。$x=0,-1,-2,\\dots$ では分母が $0$ になり, 極になる。")
    with st.expander("Γ(1/2) = √π の導き方"):
        st.latex(r"\Gamma\!\left(\tfrac12\right)=\int_0^\infty t^{-1/2}e^{-t}dt\ \overset{t=u^2}{=}\ 2\int_0^\infty e^{-u^2}du=\sqrt\pi")
        st.caption("最後はガウス積分 $\\int_{-\\infty}^{\\infty}e^{-u^2}du=\\sqrt\\pi$(「3. ガンマ関数とベータ関数の関係」の節)。")
        st.write("漸化式と組み合わせると, 例えば $\\Gamma(\\frac52)=\\frac32\\cdot\\frac12\\Gamma(\\frac12)=\\frac34\\sqrt\\pi$。")

    st.subheader("スターリングの公式($n!$ の近似)")
    st.latex(r"n!=\Gamma(n+1)\sim\sqrt{2\pi n}\left(\frac ne\right)^n\qquad(n\to\infty)")
    n = np.arange(1, 31)
    exact = np.array([math.lgamma(k + 1) for k in n])
    stir = 0.5 * np.log(2 * PI * n) + n * (np.log(n) - 1)
    rel = 1 - np.exp(stir - exact)
    fig = go.Figure(go.Scatter(x=n, y=rel * 100, mode="lines+markers", line=dict(color=C4), name="相対誤差"))
    layout(fig, title="スターリングの公式の相対誤差 [%](約 1/(12n) で 0 に近づく)", xlab="n", height=300, legend=False)
    show(fig)
    f10, st10 = f"{math.factorial(10):,}".replace(",", "{,}"), f"{math.exp(stir[9]):,.0f}".replace(",", "{,}")
    st.caption(f"例:$10!={f10}$, スターリングの近似 $\\approx{st10}$(相対誤差 ${rel[9] * 100:.2f}\\ \\%$)")

    with st.expander("練習問題"):
        st.markdown("**問1** $\\Gamma(5)$, $\\Gamma\\left(\\frac72\\right)$ を求めよ。")
        st.markdown("**問2** $\\displaystyle\\int_0^\\infty x^3e^{-2x}dx$ を, ガンマ関数を使って求めよ。")
        st.markdown("**問3** $a>0$, $n$ は $0$ 以上の整数のとき $\\displaystyle\\int_0^\\infty x^{n}e^{-ax}dx$ を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_special_107"):
            st.markdown("**答1**")
            st.latex(r"\Gamma(5)=4!=24,\qquad \Gamma\!\left(\tfrac72\right)=\tfrac52\cdot\tfrac32\cdot\tfrac12\sqrt\pi=\tfrac{15}{8}\sqrt\pi")
            st.markdown("**答2**")
            st.latex(r"2x=t\ \text{とおくと}\ \int_0^\infty\left(\frac t2\right)^3e^{-t}\frac{dt}{2}=\frac{\Gamma(4)}{2^4}=\frac{6}{16}=\frac38")
            st.markdown("**答3**")
            st.markdown("問2と同じように $ax=t$ とおくと, $dx=\\dfrac{dt}{a}$ なので")
            st.latex(r"\int_0^\infty\left(\frac ta\right)^ne^{-t}\frac{dt}{a}=\frac{\Gamma(n+1)}{a^{n+1}}=\frac{n!}{a^{n+1}}")


# ============================================================
# 2. ベータ関数
# ============================================================
def tab_beta():
    st.info("区間 $[0,1]$ での積分で定義される2変数の関数。ガンマ関数で表せ, "
            "三角関数のべきの積分(ウォリス積分)や確率(ベータ分布)に現れる。")
    st.subheader("定義")
    st.latex(r"B(p,q)=\int_0^1t^{p-1}(1-t)^{q-1}\,dt\qquad(p>0,\ q>0)")
    st.latex(r"B(p,q)=B(q,p)\quad(t=1-s\ \text{とおく}),\qquad "
             r"B(p,q)=2\int_0^{\pi/2}\sin^{2p-1}\theta\,\cos^{2q-1}\theta\,d\theta\quad(t=\sin^2\theta\ \text{とおく})")
    c1, c2 = st.columns(2)
    p = c1.slider("p", 0.3, 6.0, 2.0, 0.1, key="sb_p")
    q = c2.slider("q", 0.3, 6.0, 3.0, 0.1, key="sb_q")
    t = np.linspace(1e-4, 1 - 1e-4, 1500)
    y = t ** (p - 1) * (1 - t) ** (q - 1)
    num = beta_num(p, q)
    ex = beta_exact(p, q)
    cA, cB = st.columns(2)
    with cA:
        fig = go.Figure(go.Scatter(x=t, y=np.minimum(y, 8), mode="lines", fill="tozeroy", line=dict(color=C1),
                                   name="t^{p−1}(1−t)^{q−1}"))
        layout(fig, title=f"被積分関数(面積 = B({p:g}, {q:g}))", xlab="t", height=360, legend=False,
               yrange=(0, min(max(y.max(), 0.2) * 1.15, 8)))
        show(fig)
        st.caption("$p<1$ なら $t=0$ で, $q<1$ なら $t=1$ で被積分関数が無限大になるが, 面積は有限(広義積分が収束)。")
    with cB:
        m1, m2 = st.columns(2)
        m1.metric("数値積分 $B(p,q)$", f"{num:.6f}")
        m2.metric(r"$\dfrac{\Gamma(p)\Gamma(q)}{\Gamma(p+q)}$", f"{ex:.6f}")
        st.latex(r"B(p,q)=\frac{\Gamma(p)\,\Gamma(q)}{\Gamma(p+q)}")
        if abs(p - round(p)) < 1e-9 and abs(q - round(q)) < 1e-9:
            P, Q = int(round(p)), int(round(q))
            st.latex(rf"B({P},{Q})=\frac{{{P - 1}!\,{Q - 1}!}}{{{P + Q - 1}!}}=\frac{{{math.factorial(P - 1) * math.factorial(Q - 1)}}}"
                     rf"{{{math.factorial(P + Q - 1)}}}" + (rf"=\frac{{{_fr(P, Q).numerator}}}{{{_fr(P, Q).denominator}}}" if _fr(P, Q).numerator != math.factorial(P - 1) * math.factorial(Q - 1) else ""))
        th = np.linspace(1e-4, PI / 2 - 1e-4, 1200)
        yt = 2 * np.sin(th) ** (2 * p - 1) * np.cos(th) ** (2 * q - 1)
        fig = go.Figure(go.Scatter(x=th, y=np.minimum(yt, 8), mode="lines", fill="tozeroy", line=dict(color=C3),
                                   name="三角関数型"))
        fig.update_xaxes(tickvals=[0, PI / 4, PI / 2], ticktext=["0", "π/4", "π/2"])
        layout(fig, title="三角関数型 2 sin^{2p−1}θ cos^{2q−1}θ(面積は同じ)", xlab="θ", height=260, legend=False,
               yrange=(0, min(max(yt.max(), 0.2) * 1.15, 8)))
        show(fig)

    with st.expander("練習問題"):
        st.markdown("**問1** $\\displaystyle\\int_0^1x^2(1-x)^3dx$ をベータ関数を使って求めよ。")
        st.markdown("**問2** $\\displaystyle\\int_0^1\\sqrt{x(1-x)}\\,dx$ を求めよ。")
        st.markdown("**問3** $\\displaystyle\\int_0^{\\pi/2}\\sin^3\\theta\\cos^2\\theta\\,d\\theta$ を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_special_159"):
            st.markdown("**答1**")
            st.markdown("$p-1=2,\\ q-1=3$ より $p=3,\\ q=4$。")
            st.latex(r"B(3,4)=\frac{2!\,3!}{6!}=\frac{12}{720}=\frac{1}{60}")
            st.markdown("**答2**")
            st.markdown("$\\sqrt{x(1-x)}=x^{1/2}(1-x)^{1/2}$ なので $p=q=\\dfrac32$。")
            st.latex(r"B\!\left(\tfrac32,\tfrac32\right)=\frac{\Gamma(\frac32)^2}{\Gamma(3)}=\frac{(\frac12\sqrt\pi)^2}{2}=\frac\pi8")
            st.caption("(半径 $\\frac12$ の半円の面積と同じ。$y=\\sqrt{x(1-x)}$ は中心 $\\left(\\frac12,0\\right)$, 半径 $\\frac12$ の上半円)")
            st.markdown("**答3**")
            st.latex(r"2p-1=3,\ 2q-1=2\ \Rightarrow\ \frac12B\!\left(2,\tfrac32\right)=\frac12\cdot\frac{\Gamma(2)\Gamma(\frac32)}{\Gamma(\frac72)}"
                     r"=\frac12\cdot\frac{\frac12\sqrt\pi}{\frac{15}{8}\sqrt\pi}=\frac{2}{15}")


# ============================================================
# 3. ガンマ関数とベータ関数の関係(ガウス積分, ウォリス積分)
# ============================================================
def double_factorial(n):
    return 1 if n <= 0 else n * double_factorial(n - 2)


def tab_relation():
    st.info("2つの積分の積を2重積分に直し, 変数変換する, という同じ考え方で, "
            "ガウス積分と $B(p,q)=\\dfrac{\\Gamma(p)\\Gamma(q)}{\\Gamma(p+q)}$ の関係が導ける。")
    st.subheader("ガウス積分")
    st.latex(r"I=\int_{-\infty}^{\infty}e^{-x^2}dx,\qquad I^2=\iint_{\mathbb R^2}e^{-(x^2+y^2)}dxdy"
             r"=\int_0^{2\pi}\!\!\int_0^\infty e^{-r^2}r\,dr\,d\theta=\pi\quad\Longrightarrow\quad I=\sqrt\pi")
    R = st.slider("積分範囲(正方形 |x|, |y| ≤ R と円 r ≤ R)", 0.3, 3.0, 1.5, 0.1, key="sr_R")
    sq = math.erf(R) ** 2 * PI
    disk = PI * (1 - math.exp(-R * R))
    g = np.linspace(-3, 3, 121)
    X, Y = np.meshgrid(g, g)
    fig = go.Figure(go.Surface(x=g, y=g, z=np.exp(-X ** 2 - Y ** 2), colorscale="Blues", opacity=0.85, showscale=False))
    th = np.linspace(0, 2 * PI, 200)
    fig.add_trace(go.Scatter3d(x=R * np.cos(th), y=R * np.sin(th), z=0 * th, mode="lines", line=dict(color=C2, width=6),
                               name="円 r = R"))
    fig.add_trace(go.Scatter3d(x=[-R, R, R, -R, -R], y=[-R, -R, R, R, -R], z=[0] * 5, mode="lines",
                               line=dict(color=C4, width=6), name="正方形"))
    fig.update_layout(height=440, margin=dict(l=0, r=0, t=10, b=0), scene=dict(aspectmode="cube"))
    cA, cB = st.columns([3, 2])
    with cA:
        show(fig)
    with cB:
        st.metric(r"円の上の体積 $\pi(1-e^{-R^2})$", f"{disk:.6f}")
        st.metric(r"正方形の上の体積 $\left(\int_{-R}^{R}e^{-x^2}dx\right)^2$", f"{sq:.6f}")
        st.metric(r"$R\to\infty$ の極限 $\pi$", f"{PI:.6f}")
        st.caption("正方形は半径 $R$ の円より大きく, 半径 $\\sqrt2R$ の円より小さい。$R\\to\\infty$ で両方とも $\\pi$ に近づくので, $I^2=\\pi$。")

    st.subheader("ベータ関数とガンマ関数の関係")
    st.latex(r"B(p,q)=\frac{\Gamma(p)\,\Gamma(q)}{\Gamma(p+q)}")
    with st.expander("導き方の流れ"):
        st.latex(r"\Gamma(p)\Gamma(q)=\int_0^\infty\!\!\int_0^\infty u^{p-1}v^{q-1}e^{-(u+v)}du\,dv")
        st.write("$u=x^2,\\ v=y^2$ とおいて極座標 $x=r\\cos\\theta,\\ y=r\\sin\\theta$ に直すと, ")
        st.latex(r"=4\int_0^{\pi/2}\!\!\int_0^\infty r^{2(p+q)-1}e^{-r^2}\cos^{2p-1}\theta\sin^{2q-1}\theta\,dr\,d\theta"
                 r"=\Gamma(p+q)\cdot B(p,q)")
        st.caption("$r$ の積分が $\\dfrac{\\Gamma(p+q)}{2}$, $\\theta$ の積分が $\\dfrac{B(p,q)}{2}$ になる(ベータ関数の三角関数型)。")

    st.subheader("ウォリス積分")
    st.latex(r"W_n=\int_0^{\pi/2}\sin^n\theta\,d\theta=\frac12B\!\left(\frac{n+1}{2},\frac12\right)"
             r"=\begin{cases}\dfrac{(n-1)!!}{n!!}\cdot\dfrac\pi2&(n\ \text{偶数})\\[2mm]\dfrac{(n-1)!!}{n!!}&(n\ \text{奇数})\end{cases}")
    n = st.slider("n", 0, 12, 4, key="sr_n")
    th = np.linspace(0, PI / 2, 600)
    num = float(trapz(np.sin(th) ** n, th))
    frac = rf"\dfrac{{{double_factorial(n - 1)}}}{{{double_factorial(n)}}}" if n > 0 else "1"
    exact = double_factorial(n - 1) / double_factorial(n) * (PI / 2 if n % 2 == 0 else 1) if n > 0 else PI / 2
    fig = go.Figure(go.Scatter(x=th, y=np.sin(th) ** n, mode="lines", fill="tozeroy", line=dict(color=C1),
                               name=f"sin^{n} θ"))
    fig.update_xaxes(tickvals=[0, PI / 4, PI / 2], ticktext=["0", "π/4", "π/2"])
    layout(fig, title=f"sin^{n} θ と W_{n}", xlab="θ", height=300, legend=False)
    show(fig)
    st.write(f"$W_{{{n}}}$:数値積分 $\\mathbf{{{num:.6f}}}$, 公式 ${frac}{'\\cdot\\dfrac{\\pi}{2}' if n % 2 == 0 else ''}=\\mathbf{{{exact:.6f}}}$")
    st.caption("漸化式 $W_n=\\frac{n-1}{n}W_{n-2}$(部分積分)からも同じ結果が得られる。")


# ============================================================
# 4. ガンマ関数の相補公式
# ============================================================
REFL_SPECIAL = [  # (s の TeX, s, Γ(s)Γ(1-s) の TeX)
    (r"\frac12", 0.5, r"\pi"), (r"\frac13", 1 / 3, r"\frac{2\pi}{\sqrt3}"), (r"\frac14", 0.25, r"\sqrt2\,\pi"),
    (r"\frac16", 1 / 6, r"2\pi"),
]


def refl_integral_num(s, n=40001):
    """∫_{-∞}^{∞} e^{sx}/(1+e^x) dx(0 < s < 1)の数値積分"""
    x = np.linspace(-60 / s, 60 / (1 - s), n)
    f = np.exp(s * x - np.logaddexp(0, x))          # e^{sx}/(1+e^x) を桁あふれなしで
    return float(trapz(f, x))


def tab_reflection():
    st.info("ガンマ関数には, $\\Gamma(s)$ と $\\Gamma(1-s)$ を掛けると三角関数になる, という美しい関係(**相補公式**, 反射公式)がある。"
            "これを使うと $\\Gamma\\left(\\frac12\\right)=\\sqrt\\pi$ がすぐに出るほか, $\\int_0^\\infty\\frac{x^{m-1}}{1+x^n}dx$ のような積分も計算できる。"
            "証明の最後の段階には, 複素関数の**留数定理**を使う。")

    st.subheader("1. 相補公式")
    st.latex(r"\Gamma(s)\,\Gamma(1-s)=\frac{\pi}{\sin\pi s}\qquad(s\ \text{は整数でない})")
    st.markdown("左辺は $s=0,\\pm1,\\pm2,\\dots$ で $\\Gamma(s)$ か $\\Gamma(1-s)$ の極になり, 右辺も $\\sin\\pi s=0$ となる同じ点で発散する。"
                "両辺のグラフはぴったり重なる。")
    c = st.columns([1, 2])
    s0 = c[0].slider("s", -2.4, 3.4, 0.3, 0.05, key="rf_s")
    if abs(s0 - round(s0)) < 1e-9:
        c[0].warning("$s$ が整数のときは両辺とも定義されない。")
    else:
        lhs = gamma_signed(s0) * gamma_signed(1 - s0)
        c[0].latex(rf"\Gamma({s0:g})\,\Gamma({1 - s0:g})\approx{lhs:.6f}")
        c[0].latex(rf"\frac{{\pi}}{{\sin({s0:g}\pi)}}\approx{PI / math.sin(PI * s0):.6f}")
    xs = np.linspace(-2.5, 3.5, 2401)
    with np.errstate(divide="ignore", invalid="ignore"):
        rhs = PI / np.sin(PI * xs)
    rhs = np.where(np.abs(rhs) > 30, np.nan, rhs)
    lhs = np.array([gamma_signed(x) * gamma_signed(1 - x) if abs(x - round(x)) > 1e-3 else np.nan for x in xs])
    lhs = np.where(np.abs(lhs) > 30, np.nan, lhs)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=rhs, name="π / sin πs", line=dict(color=GRAY, width=6)))
    fig.add_trace(go.Scatter(x=xs, y=lhs, name="Γ(s) Γ(1 − s)", line=dict(color=C1, width=2, dash="dash")))
    for k in range(-2, 4):
        fig.add_vline(x=k, line=dict(color="#ccc", dash="dot"))
    if abs(s0 - round(s0)) > 1e-9:
        fig.add_trace(go.Scatter(x=[s0], y=[PI / math.sin(PI * s0)], mode="markers", marker=dict(size=11, color=C2), name="選んだ s"))
    layout(fig, None, xlab="s", height=380, yrange=[-15, 15])
    with c[1]:
        show(fig)
    st.markdown("**すぐにわかること**")
    st.markdown("| $s$ | " + " | ".join(f"${t}$" for t, _, _ in REFL_SPECIAL) + " |\n|---|" + "---|" * len(REFL_SPECIAL) + "\n"
                "| $\\Gamma(s)\\Gamma(1-s)$ | " + " | ".join(f"${v}$" for _, _, v in REFL_SPECIAL) + " |")
    st.markdown("- $s=\\frac12$ とすると $\\Gamma\\left(\\frac12\\right)^2=\\pi$, $\\Gamma\\left(\\frac12\\right)>0$ より $\\Gamma\\left(\\frac12\\right)=\\sqrt\\pi$"
                "(「3. ガンマ関数とベータ関数の関係」のガウス積分と同じ結果)。\n"
                "- $\\Gamma(1+s)=s\\Gamma(s)$ と組み合わせると $\\Gamma(1+s)\\Gamma(1-s)=\\dfrac{\\pi s}{\\sin\\pi s}$。"
                "$s\\to0$ で両辺が $1$ に近づくことも確かめられる。\n"
                "- $\\Gamma\\left(\\frac13\\right)$ の値そのものは簡単な形では書けないが, $\\Gamma\\left(\\frac13\\right)\\Gamma\\left(\\frac23\\right)=\\dfrac{2\\pi}{\\sqrt3}$ のように**積**は求まる。")

    st.subheader("2. 証明の準備:ベータ関数から実積分へ")
    st.markdown("$0<s<1$ とする。「3. ガンマ関数とベータ関数の関係」の $B(p,q)=\\dfrac{\\Gamma(p)\\Gamma(q)}{\\Gamma(p+q)}$ で $p=s$, $q=1-s$ とすると, $\\Gamma(1)=1$ より")
    st.latex(r"\Gamma(s)\Gamma(1-s)=B(s,1-s)=\int_0^1u^{s-1}(1-u)^{-s}\,du")
    st.markdown("$u=\\dfrac{t}{1+t}$($du=\\dfrac{dt}{(1+t)^2}$, $1-u=\\dfrac{1}{1+t}$)と置換し, さらに $t=e^x$ と置換すると")
    st.latex(r"\Gamma(s)\Gamma(1-s)=\int_0^\infty\frac{t^{s-1}}{1+t}\,dt=\int_{-\infty}^{\infty}\frac{e^{sx}}{1+e^x}\,dx")
    st.markdown("あとはこの積分が $\\dfrac{\\pi}{\\sin\\pi s}$ になることを示せばよい。ここで複素関数の留数定理を使う。")
    c = st.columns([1, 2])
    s1 = c[0].slider("s(0 < s < 1)", 0.05, 0.95, 0.3, 0.05, key="rf_s2")
    c[0].metric(r"$\int_{-\infty}^{\infty} \frac{e^{sx}}{1+e^x}\,dx$(数値積分)", f"{refl_integral_num(s1):.6f}")
    c[0].metric(r"$\pi / \sin \pi s$", f"{PI / math.sin(PI * s1):.6f}")
    x = np.linspace(-25, 25, 1001)
    fx = np.exp(s1 * x - np.logaddexp(0, x))
    fig = go.Figure(go.Scatter(x=x, y=fx, fill="tozeroy", line=dict(color=C1), name="e^{sx}/(1+e^x)"))
    layout(fig, "被積分関数(左は e^{sx}, 右は e^{−(1−s)x} のように減衰)", xlab="x", height=300)
    with c[1]:
        show(fig)

    st.subheader("3. 留数定理による計算(概略)")
    st.markdown("$f(z)=\\dfrac{e^{sz}}{1+e^z}$ を, 実軸上の $[-R,R]$ と, それを $2\\pi i$ だけ上に平行移動した辺からなる**長方形**の周に沿って積分する。")
    st.markdown("1. $e^{z+2\\pi i}=e^z$ なので, 上の辺では $f(x+2\\pi i)=e^{2\\pi is}f(x)$。向きは逆なので, 上下の辺の和は $(1-e^{2\\pi is})\\int_{-R}^{R}f(x)\\,dx$。\n"
                "2. 縦の辺の積分は $R\\to\\infty$ で $0$ になる($0<s<1$ を使う)。\n"
                "3. 長方形の内部の極は $1+e^z=0$ となる $z=\\pi i$ だけで, 留数は $\\mathrm{Res}=\\dfrac{e^{s\\pi i}}{e^{\\pi i}}=-e^{\\pi is}$。")
    st.latex(r"(1-e^{2\pi is})\int_{-\infty}^{\infty}\frac{e^{sx}}{1+e^x}\,dx=2\pi i\cdot(-e^{\pi is})"
             r"\ \Longrightarrow\ \int_{-\infty}^{\infty}\frac{e^{sx}}{1+e^x}\,dx=\frac{2\pi i}{e^{\pi is}-e^{-\pi is}}=\frac{\pi}{\sin\pi s}")
    with st.expander("途中の計算を詳しく見る(極の求め方・留数・各辺の評価)"):
        from topics.complex_fn import rect_detail_exp
        rect_detail_exp(float(s1), 10.0)
    st.caption("長方形の積分路を動かして, 各辺の積分を確かめるページは ④ 複素関数 第2章「5++. 実積分への応用(長方形の積分路)」。"
               "$0<s<1$ で示したあと, 両辺を $s$ の関数として延長すると, 整数以外のすべての $s$ で成り立つ($\\Gamma(s+1)=s\\Gamma(s)$ と $\\sin\\pi(s+1)=-\\sin\\pi s$ から)。")

    st.subheader("4. 応用:$\\displaystyle\\int_0^\\infty\\frac{x^{m-1}}{1+x^n}\\,dx$")
    st.markdown("$t=x^n$ と置換すると $dx=\\dfrac1n t^{\\frac1n-1}dt$ で")
    st.latex(r"\int_0^\infty\frac{x^{m-1}}{1+x^n}\,dx=\frac1n\int_0^\infty\frac{t^{\frac mn-1}}{1+t}\,dt"
             r"=\frac1n\Gamma\!\left(\frac mn\right)\Gamma\!\left(1-\frac mn\right)=\frac{\pi}{n\sin\frac{m\pi}{n}}\qquad(0<m<n)")
    c = st.columns([1, 2])
    nn = c[0].select_slider("n", [2, 3, 4, 5, 6, 8], 4, key="rf_n")
    mm = c[0].select_slider("m", list(range(1, nn)), 1, key="rf_m")
    xg = np.exp(np.linspace(-40, 40 / max(nn - mm, 1), 60001))
    num = float(trapz(xg ** mm / (1 + xg ** nn), np.log(xg)))
    c[0].latex(rf"\int_0^\infty\frac{{{'x^{' + str(mm - 1) + '}' if mm > 2 else ('x' if mm == 2 else '1')}}}{{1+x^{{{nn}}}}}\,dx")
    c[0].metric("数値積分", f"{num:.6f}")
    c[0].metric(r"$\pi / (n \sin (m\pi/n))$", f"{PI / (nn * math.sin(mm * PI / nn)):.6f}")
    xx = np.linspace(0, 4, 801)
    fig = go.Figure(go.Scatter(x=xx, y=xx ** (mm - 1) / (1 + xx ** nn), fill="tozeroy", line=dict(color=C3)))
    layout(fig, None, xlab="x", height=280)
    with c[1]:
        show(fig)

    st.subheader("5. 歴史")
    with fold("年表"):
        st.markdown(r"""
| 年 | できごと |
|---|---|
| 1729〜1730 | オイラー(L. Euler)がゴールドバッハへの手紙で, 階乗を整数でない数に広げる式(のちのガンマ関数)を示す |
| 1772 | オイラーが論文(E421)の §43 で相補公式を示す(オイラーの記法では $[\lambda]\cdot[-\lambda]=\dfrac{\pi\lambda}{\sin\pi\lambda}$, $[\lambda]=\lambda!$) |
| 1781 発表(1794 刊行) | オイラーが論文で $\int_0^\infty\frac{x^{m-1}}{1+x^n}dx=\frac{\pi}{n\sin\frac{m\pi}{n}}$ をまとめる(以前に見つけていたと書いている) |
| 19世紀初め | ルジャンドル(A.-M. Legendre)がガンマ関数に記号 $\Gamma$ を使う |
| 1820年代〜 | コーシー(A.-L. Cauchy)の留数の理論により, このような実積分を複素積分で統一的に計算できるようになる |
""")
    st.caption("ガンマ関数の歴史の全体像は Davis(1959)の解説が詳しい。")

    with st.expander("練習問題"):
        st.markdown("**問1** $\\Gamma\\left(\\frac14\\right)\\Gamma\\left(\\frac34\\right)$ を求めよ。")
        st.markdown("**問2** $\\Gamma\\left(\\frac43\\right)\\Gamma\\left(\\frac23\\right)$ を求めよ。")
        st.markdown("**問3** $\\displaystyle\\int_0^\\infty\\frac{dx}{1+x^3}$ を求めよ。")
        st.markdown("**問4** $\\displaystyle\\int_0^\\infty\\frac{dt}{\\sqrt t\\,(1+t)}$ を相補公式を使って求め, $t=u^2$ と置換して直接計算した値と比べよ。")
        if st.toggle("解答・解説を表示", key="pr_sp_refl"):
            st.markdown("**答1** $s=\\frac14$ で $\\dfrac{\\pi}{\\sin\\frac\\pi4}=\\sqrt2\\,\\pi$。")
            st.markdown("**答2** $\\Gamma\\left(\\frac43\\right)=\\frac13\\Gamma\\left(\\frac13\\right)$ より $\\dfrac13\\cdot\\dfrac{\\pi}{\\sin\\frac\\pi3}=\\dfrac13\\cdot\\dfrac{2\\pi}{\\sqrt3}=\\dfrac{2\\sqrt3}{9}\\pi$。")
            st.markdown("**答3** $m=1$, $n=3$ で $\\dfrac{\\pi}{3\\sin\\frac\\pi3}=\\dfrac{2\\pi}{3\\sqrt3}=\\dfrac{2\\sqrt3}{9}\\pi$。")
            st.markdown("**答4** $\\int_0^\\infty\\dfrac{t^{s-1}}{1+t}dt$ で $s=\\frac12$ の場合なので $\\Gamma\\left(\\frac12\\right)^2=\\pi$。$t=u^2$ とすると, $dt=2u\\,du$ で $\\int_0^\\infty\\dfrac{2\\,du}{1+u^2}=2\\cdot\\dfrac\\pi2=\\pi$ で一致する。")

    from topics.fourier_apps import refs
    from topics.fourier_kernels import page_refs
    page_refs([("euler1772", "相補公式(§43)。"), ("euler1794", r"$\int_0^\infty \frac{x^{m-1}}{1+x^n}\,dx$ の公式。"), ("davis1959", "ガンマ関数の歴史の解説。"),
               ("ahlfors1979", "留数による実積分の計算。"), ("nist2010", "第5章:ガンマ関数の公式。")])
    refs([("DLMF §5.5 Gamma Function: Functional Relations", "https://dlmf.nist.gov/5.5", "相補公式(5.5.3)などの関係式(英語)"),
          ("Euler and the Multiplication Formula for the Γ-Function(arXiv:1901.03400)", "https://arxiv.org/abs/1901.03400",
           "オイラーの論文 E421 の相補公式(§43)の解説(英語)"),
          ("On the values of integrals with the variable taken from x=0 to x=∞(arXiv:0705.4640)", "https://arxiv.org/abs/0705.4640",
           "オイラーの論文(1781 年発表)の英訳(英語)")])
