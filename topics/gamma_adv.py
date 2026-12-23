"""⑦ 特殊関数 ガンマ関数の発展:sin の無限積とバーゼル問題 / 分数階積分とアーベル積分方程式"""
import math

import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy.integrate import quad
from scipy.special import gamma

from common import C1, C2, C3, C4, GRAY, layout, show

PI = math.pi


# ============================================================
# 発展1. sin の無限積とバーゼル問題
# ============================================================
def sin_partial_product(s, N):
    """π s Π_{n=1}^{N} (1 − s²/n²)"""
    s = np.asarray(s, dtype=float)
    p = PI * s
    for n in range(1, N + 1):
        p = p * (1 - s * s / (n * n))
    return p


def gauss_gamma(s, n):
    """ガウスの公式の第 n 近似 n! n^s / (s(s+1)…(s+n))(s > 0)"""
    return math.exp(math.lgamma(n + 1) + s * math.log(n) - sum(math.log(s + k) for k in range(n + 1)))


def tab_sin_product():
    st.info("多項式は零点がわかれば $(x-a_1)(x-a_2)\\cdots$ と因数分解できる。"
            "$\\sin\\pi s$ の零点は整数 $s=0,\\pm1,\\pm2,\\dots$ なので, 同じように「無限個の因数の積」で書けそうである。"
            "オイラーはこの考えで $\\sum\\frac1{n^2}=\\frac{\\pi^2}{6}$(**バーゼル問題**)を解いた。"
            "このページでは, その積の公式を「4. ガンマ関数の相補公式」から導く。")

    st.subheader("1. sin の無限積")
    st.latex(r"\sin\pi s=\pi s\prod_{n=1}^{\infty}\left(1-\frac{s^2}{n^2}\right)"
             r"=\pi s\left(1-\frac{s^2}{1^2}\right)\left(1-\frac{s^2}{2^2}\right)\left(1-\frac{s^2}{3^2}\right)\cdots")
    st.markdown("右辺の因数 $1-\\frac{s^2}{n^2}=\\left(1-\\frac sn\\right)\\left(1+\\frac sn\\right)$ は $s=\\pm n$ で $0$ になる。"
                "先頭の $\\pi s$ は, $s\\to0$ で $\\sin\\pi s\\approx\\pi s$ となるように合わせた定数である。"
                "$N$ 個で打ち切った積を $P_N(s)$ として, $\\sin\\pi s$ に近づく様子を見る。")
    c = st.columns([1, 2])
    N = c[0].slider("掛ける因数の個数 N", 1, 60, 3, key="bp_N")
    s0 = c[0].slider("s", -3.0, 3.0, 0.5, 0.05, key="bp_s")
    c[0].metric("$P_N(s)$", f"{float(sin_partial_product(s0, N)):.6f}")
    c[0].metric("$\\sin\\pi s$", f"{math.sin(PI * s0):.6f}")
    c[0].caption("$s$ が大きいほど, 近づくのに多くの因数が要る。")
    xs = np.linspace(-3.5, 3.5, 1401)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=np.sin(PI * xs), name="sin πs", line=dict(color=GRAY, width=6)))
    fig.add_trace(go.Scatter(x=xs, y=sin_partial_product(xs, N), name=f"P_{N}(s)", line=dict(color=C1, width=2)))
    fig.add_trace(go.Scatter(x=[s0], y=[float(sin_partial_product(s0, N))], mode="markers",
                             marker=dict(size=10, color=C2), name="選んだ s"))
    layout(fig, None, xlab="s", height=360, yrange=[-3, 3])
    with c[1]:
        show(fig)

    st.subheader("2. 相補公式からの導出")
    st.markdown("**(a) ガウスの公式**  $\\Gamma(s)=\\int_0^\\infty t^{s-1}e^{-t}dt$ の $e^{-t}$ を $\\left(1-\\frac tn\\right)^n$ で近似する"
                "($n\\to\\infty$ で $e^{-t}$ に近づく)。$t=nu$ と置換すると, ベータ関数 $B(s,n+1)$ が現れ, 部分積分を $n$ 回くり返して")
    st.latex(r"\int_0^n t^{s-1}\left(1-\frac tn\right)^n dt=n^s\int_0^1u^{s-1}(1-u)^n\,du=n^s B(s,n+1)"
             r"=\frac{n!\,n^s}{s(s+1)(s+2)\cdots(s+n)}")
    st.latex(r"\therefore\quad\Gamma(s)=\lim_{n\to\infty}\frac{n!\,n^s}{s(s+1)(s+2)\cdots(s+n)}\qquad(s>0)")
    c = st.columns([1, 2])
    gn = c[0].select_slider("n", [1, 2, 5, 10, 20, 50, 100, 1000, 10000], 10, key="bp_gn")
    c[0].latex(rf"\frac{{{gn}!\,{gn}^{{1/2}}}}{{\frac12\cdot\frac32\cdots\left({gn}+\frac12\right)}}\approx{gauss_gamma(0.5, gn):.6f}")
    c[0].latex(rf"\Gamma\left(\tfrac12\right)=\sqrt\pi\approx{math.sqrt(PI):.6f}")
    ns = np.unique(np.logspace(0, 4, 60).astype(int))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ns, y=[gauss_gamma(0.5, int(n)) for n in ns], mode="lines+markers", name="第 n 近似(s = 1/2)",
                             line=dict(color=C1)))
    fig.add_hline(y=math.sqrt(PI), line=dict(color=GRAY, dash="dash"), annotation_text="√π")
    fig.update_xaxes(type="log")
    layout(fig, None, xlab="n", height=280)
    with c[1]:
        show(fig)
    st.caption("収束はゆっくりで, 誤差はおよそ $\\frac{s(s+1)}{2n}$ の割合で減る。")

    st.markdown("**(b) 積 $\\Gamma(s)\\Gamma(-s)$**  $s$ を $-s$ に変えた式と掛けると, $n!\\,n^s$ と $n!\\,n^{-s}$ の $n^{\\pm s}$ が打ち消し合う。分母は")
    st.latex(r"s(s+1)\cdots(s+n)\cdot(-s)(1-s)\cdots(n-s)=-s^2\prod_{k=1}^{n}(k^2-s^2)=-s^2\,(n!)^2\prod_{k=1}^{n}\left(1-\frac{s^2}{k^2}\right)")
    st.markdown("なので, $\\Gamma(1-s)=-s\\,\\Gamma(-s)$ と合わせて")
    st.latex(r"\Gamma(s)\Gamma(1-s)=-s\,\Gamma(s)\Gamma(-s)=\frac{1}{\displaystyle s\prod_{k=1}^{\infty}\left(1-\frac{s^2}{k^2}\right)}")
    st.markdown("**(c) 相補公式と比べる**  左辺は $\\dfrac{\\pi}{\\sin\\pi s}$ なので, 逆数をとって $\\pi$ を掛けると 1. の無限積の公式になる。")
    st.caption("(b) で $-s$ を代入するところは $s>0$ の公式の範囲を超えている。"
               "正確には, ガウスの公式が整数でないすべての $s$ で成り立つ(ガンマ関数を $\\Gamma(s+1)=s\\Gamma(s)$ で延長したものと一致する)ことを使う。")

    st.subheader("3. バーゼル問題:$\\displaystyle\\sum_{n=1}^\\infty\\frac1{n^2}=\\frac{\\pi^2}{6}$")
    st.markdown("両辺を $\\pi s$ で割って, $s^2$ の係数を比べる。左辺はマクローリン展開から")
    st.latex(r"\frac{\sin\pi s}{\pi s}=1-\frac{\pi^2}{6}s^2+\frac{\pi^4}{120}s^4-\cdots")
    st.markdown("右辺の積を展開すると, $s^2$ の項は「どれか1つの因数から $-\\frac{s^2}{n^2}$ を選び, 残りはすべて $1$ を選ぶ」ときに出るので")
    st.latex(r"\prod_{n=1}^{\infty}\left(1-\frac{s^2}{n^2}\right)=1-\left(\sum_{n=1}^{\infty}\frac{1}{n^2}\right)s^2+\cdots"
             r"\quad\Longrightarrow\quad\sum_{n=1}^{\infty}\frac1{n^2}=\frac{\pi^2}{6}")
    st.markdown("$s^4$ の項は「2つの因数から選ぶ」組合せの和 $\\displaystyle\\sum_{m<n}\\frac{1}{m^2n^2}=\\frac12\\left\\{\\left(\\sum\\frac1{n^2}\\right)^2-\\sum\\frac1{n^4}\\right\\}$ で, "
                "これが $\\frac{\\pi^4}{120}$ に等しいことから")
    st.latex(r"\sum_{n=1}^{\infty}\frac1{n^4}=\left(\frac{\pi^2}{6}\right)^2-2\cdot\frac{\pi^4}{120}=\frac{\pi^4}{90}")
    c = st.columns([1, 2])
    M = c[0].select_slider("足す項数 M", [10, 20, 50, 100, 200, 500, 1000, 5000], 100, key="bp_M")
    k = np.arange(1, M + 1)
    s2, s4 = float(np.sum(1 / k ** 2)), float(np.sum(1 / k ** 4))
    c[0].markdown(f"$\\sum_{{n\\le {M}}}\\frac1{{n^2}}\\approx{s2:.6f}$, $\\frac{{\\pi^2}}6\\approx{PI ** 2 / 6:.6f}$  \n"
                  f"$\\sum_{{n\\le {M}}}\\frac1{{n^4}}\\approx{s4:.8f}$, $\\frac{{\\pi^4}}{{90}}\\approx{PI ** 4 / 90:.8f}$")
    c[0].caption("$\\sum 1/n^2$ の誤差はおよそ $\\frac1M$ で, ゆっくり近づく。")
    kk = np.unique(np.logspace(0, math.log10(M), 80).astype(int))
    cs = np.cumsum(1 / np.arange(1, M + 1) ** 2)
    fig = go.Figure(go.Scatter(x=kk, y=cs[kk - 1], mode="lines", line=dict(color=C1), name="部分和"))
    fig.add_hline(y=PI ** 2 / 6, line=dict(color=C2, dash="dash"), annotation_text="π²/6")
    fig.update_xaxes(type="log")
    layout(fig, None, xlab="M", ylab="Σ 1/n²", height=280)
    with c[1]:
        show(fig)
    st.caption("同じ値を, フーリエ級数のパーセバルの等式から求める方法もある(③ フーリエ解析 第1章「3. 収束定理とパーセバルの等式」)。")

    st.subheader("4. ほかの値を代入する")
    st.markdown("- $s=\\frac12$:$1=\\dfrac\\pi2\\displaystyle\\prod_{n=1}^\\infty\\left(1-\\frac1{4n^2}\\right)$ より, **ウォリスの公式**")
    st.latex(r"\frac\pi2=\prod_{n=1}^{\infty}\frac{(2n)^2}{(2n-1)(2n+1)}=\frac{2\cdot2}{1\cdot3}\cdot\frac{4\cdot4}{3\cdot5}\cdot\frac{6\cdot6}{5\cdot7}\cdots")
    st.markdown("  「3. ガンマ関数とベータ関数の関係」のウォリス積分 $W_n$ で, $W_{2n}/W_{2n+1}\\to1$ を使っても同じ式が得られる。\n"
                "- $\\cos\\pi s=\\dfrac{\\sin 2\\pi s}{2\\sin\\pi s}$ に無限積を代入し, 偶数番目の因数を約分すると")
    st.latex(r"\cos\pi s=\prod_{n=1}^{\infty}\left(1-\frac{4s^2}{(2n-1)^2}\right)\quad\Longrightarrow\quad\sum_{n=1}^{\infty}\frac{1}{(2n-1)^2}=\frac{\pi^2}{8}"
             r"\quad(s^2\text{ の係数})")
    wn = np.arange(1, 2001)
    wp = np.cumprod((2 * wn) ** 2 / ((2 * wn - 1) * (2 * wn + 1)))
    st.caption(f"確認:ウォリスの積を $n\\le 2000$ まで掛けると ${wp[-1]:.6f}$, $\\frac\\pi2\\approx{PI / 2:.6f}$。")

    st.subheader("5. 歴史")
    st.markdown(r"""
| 年 | できごと |
|---|---|
| 1650 | メンゴリ(P. Mengoli)が $\sum\frac1{n^2}$ の値を問う |
| 1689 | ヤコブ・ベルヌーイ(Jakob Bernoulli)が無限級数の論文でこの問題を取り上げ, 広く知られる(のちに「バーゼル問題」と呼ばれる) |
| 1735 | オイラー(L. Euler)がペテルブルクのアカデミーで $\sum\frac1{n^2}=\frac{\pi^2}{6}$ を発表(論文 E41, 1740年刊行)。$\sin$ を零点で因数分解する考えを使い, $\sum\frac1{n^4},\ \sum\frac1{n^6},\dots$ も求めた |
| 1876 | ワイエルシュトラス(K. Weierstrass)が整関数の因数分解定理を発表し, このような無限積が厳密に扱えるようになる |
""")
    st.caption("オイラーの当初の議論は「多項式と同じように因数分解できる」という類推に頼っていた。"
               "このページの導出は, ガンマ関数(ガウスの公式と相補公式)を経由することで, その類推を正当化している。")

    with st.expander("練習問題"):
        st.markdown("**問1** $\\displaystyle\\sum_{n=1}^\\infty\\frac1{n^2}=\\frac{\\pi^2}{6}$ から, 偶数番目の項を引いて $\\displaystyle\\sum_{n=1}^\\infty\\frac{1}{(2n-1)^2}$ を求めよ。")
        st.markdown("**問2** $\\displaystyle\\sum_{n=1}^\\infty\\frac{(-1)^{n+1}}{n^2}=1-\\frac14+\\frac19-\\cdots$ を求めよ。")
        st.markdown("**問3** $\\displaystyle\\prod_{n=2}^\\infty\\left(1-\\frac1{n^2}\\right)$ を, 無限積の公式で $s\\to1$ とする方法で求めよ。")
        st.markdown("**問4** 1. の公式に $s=\\frac16$ を代入して, $\\displaystyle\\prod_{n=1}^\\infty\\left(1-\\frac{1}{36n^2}\\right)$ を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_sp_basel"):
            st.markdown("**答1** 偶数番目の和は $\\sum\\frac1{(2n)^2}=\\frac14\\cdot\\frac{\\pi^2}{6}$ なので, "
                        "$\\frac{\\pi^2}{6}-\\frac{\\pi^2}{24}=\\frac{\\pi^2}{8}$(4. の $\\cos$ の無限積の結果と一致)。")
            st.markdown("**答2** 絶対収束するので, 項の順序を変えてよい。(奇数番目の和)$-$(偶数番目の和)$=\\frac{\\pi^2}{8}-\\frac{\\pi^2}{24}=\\frac{\\pi^2}{12}$。")
            st.markdown("**答3** $n=1$ の因数を除くと $\\displaystyle\\prod_{n=2}^\\infty\\left(1-\\frac{s^2}{n^2}\\right)=\\frac{\\sin\\pi s}{\\pi s(1-s^2)}$。"
                        "$s\\to1$ でロピタルの定理を使うと $\\dfrac{\\pi\\cos\\pi s}{\\pi(1-3s^2)}\\to\\dfrac{-\\pi}{-2\\pi}=\\dfrac12$。"
                        "($\\left(1-\\frac1{n^2}\\right)=\\frac{(n-1)(n+1)}{n\\cdot n}$ の積が打ち消し合うことからも $\\frac12$ とわかる。)")
            st.markdown("**答4** $s^2=\\frac1{36}$ なので $\\sin\\frac\\pi6=\\frac\\pi6\\displaystyle\\prod\\left(1-\\frac1{36n^2}\\right)$ より, $\\dfrac{1/2}{\\pi/6}=\\dfrac3\\pi$。")

    from topics.fourier_apps import refs
    from topics.fourier_kernels import page_refs
    page_refs([("euler1740", "バーゼル問題の解決($\\sum 1/n^{2k}$ の値)。"), ("aar1999", "ガンマ関数の無限積・相補公式・$\\sin$ の無限積。"),
               ("ahlfors1979", "整関数の無限積(ワイエルシュトラスの定理)。"), ("davis1959", "ガンマ関数の歴史の解説。")])
    refs([("DLMF §4.22 Infinite Products and Partial Fractions", "https://dlmf.nist.gov/4.22", "$\\sin z$, $\\cos z$ の無限積(4.22.1, 4.22.2)(英語)"),
          ("On the sums of series of reciprocals(arXiv:math/0506415)", "https://arxiv.org/abs/math/0506415",
           "オイラーの論文 E41 の英訳(英語)")])


# ============================================================
# 発展2. 分数階積分とアーベル積分方程式
# ============================================================
FA_FUNCS = {  # 名前: (TeX, 関数, 1回積分, 2回積分)
    "1": ("1", lambda t: np.ones_like(t), lambda x: x, lambda x: x ** 2 / 2),
    "x": ("x", lambda t: t, lambda x: x ** 2 / 2, lambda x: x ** 3 / 6),
    "x²": ("x^2", lambda t: t ** 2, lambda x: x ** 3 / 3, lambda x: x ** 4 / 12),
    "sin x": (r"\sin x", np.sin, lambda x: 1 - np.cos(x), lambda x: x - np.sin(x)),
    "eˣ": ("e^x", np.exp, lambda x: np.exp(x) - 1, lambda x: np.exp(x) - 1 - x),
}


@st.cache_data
def rl_integral(name, alpha, xs):
    """リーマン・リュービル積分 I^α f(x) を quad(weight='alg')で数値計算する"""
    f = FA_FUNCS[name][1]
    out = []
    for x in xs:
        if x <= 0:
            out.append(0.0)
            continue
        v, _ = quad(lambda t: float(f(np.array(t))), 0, x, weight="alg", wvar=(0, alpha - 1))
        out.append(v / gamma(alpha))
    return np.array(out)


def power_tex(c_tex, p_tex):
    return rf"{c_tex}\,x^{{{p_tex}}}"


def tab_abel():
    st.info("微分を2回すると2階微分, 積分を2回すると「2回積分」。では「$\\frac12$ 回の積分」はあるだろうか。"
            "ガンマ関数を使うと, 積分の回数を整数でない $\\alpha$ に広げられる(**分数階積分**, リーマン・リュービル積分)。"
            "その逆演算がアーベル積分方程式の解法で, 解の係数に「4. ガンマ関数の相補公式」の $\\frac{\\sin\\pi\\alpha}{\\pi}$ が現れる。")

    st.subheader("1. くり返し積分の公式")
    st.markdown("$f$ を $0$ から $x$ まで $n$ 回積分したものは, 1回の積分で書ける(コーシーの公式)。")
    st.latex(r"\underbrace{\int_0^x\!\!\int_0^{x_{n-1}}\!\!\cdots\int_0^{x_1}}_{n\ \text{回}}f(t)\,dt\cdots dx_{n-1}"
             r"=\frac{1}{(n-1)!}\int_0^x(x-t)^{n-1}f(t)\,dt")
    st.markdown("$n=2$ のときは, 積分の順序を交換して確かめられる:"
                "$\\displaystyle\\int_0^x\\!\\left(\\int_0^{u}f(t)\\,dt\\right)du=\\int_0^x f(t)\\left(\\int_t^x du\\right)dt=\\int_0^x(x-t)f(t)\\,dt$。")

    st.subheader("2. 分数階積分(リーマン・リュービル積分)")
    st.markdown("$(n-1)!=\\Gamma(n)$ なので, $n$ を正の実数 $\\alpha$ に置き換えて定義する。")
    st.latex(r"I^\alpha f(x)=\frac{1}{\Gamma(\alpha)}\int_0^x(x-t)^{\alpha-1}f(t)\,dt\qquad(\alpha>0)")
    st.markdown("$0<\\alpha<1$ では被積分関数が $t=x$ で発散するが, 指数 $\\alpha-1>-1$ なので積分は収束する。"
                "べき関数では, $t=xu$ と置換するとベータ関数になり")
    st.latex(r"I^\alpha x^k=\frac{x^{k+\alpha}}{\Gamma(\alpha)}\int_0^1(1-u)^{\alpha-1}u^k\,du=\frac{B(k+1,\alpha)}{\Gamma(\alpha)}x^{k+\alpha}"
             r"=\frac{\Gamma(k+1)}{\Gamma(k+\alpha+1)}\,x^{k+\alpha}")
    st.markdown("たとえば $I^{1/2}1=\\dfrac{2}{\\sqrt\\pi}\\sqrt x$, $I^{1/2}x=\\dfrac{4}{3\\sqrt\\pi}x^{3/2}$。"
                "$\\alpha$ を $0$ から $2$ まで動かすと, $f$ → $\\int f$ → $\\iint f$ の間をなめらかにつなぐ。")
    c = st.columns([1, 2])
    fname = c[0].selectbox("関数 f(x)", list(FA_FUNCS), index=1, key="fa_f")
    al = c[0].slider("α", 0.05, 2.0, 0.5, 0.05, key="fa_al")
    ftex, f, F1, F2 = FA_FUNCS[fname]
    xs = np.linspace(0, 3, 61)
    ia = rl_integral(fname, float(al), tuple(xs))
    c[0].latex(rf"I^{{{al:g}}}\left({ftex}\right)\Big|_{{x=3}}\approx{ia[-1]:.5f}")
    if fname in ("1", "x", "x²"):
        k = {"1": 0, "x": 1, "x²": 2}[fname]
        c[0].latex(rf"\frac{{\Gamma({k + 1})}}{{\Gamma({k + al + 1:g})}}\,3^{{{k + al:g}}}\approx{gamma(k + 1) / gamma(k + al + 1) * 3 ** (k + al):.5f}")
    fig = go.Figure()
    xf = np.linspace(0, 3, 301)
    for y, nm, dash in [(f(xf), "f(α = 0)", "dot"), (F1(xf), "∫f(α = 1)", "dash"), (F2(xf), "∬f(α = 2)", "dashdot")]:
        fig.add_trace(go.Scatter(x=xf, y=y, name=nm, line=dict(color=GRAY, dash=dash, width=1.5)))
    fig.add_trace(go.Scatter(x=xs, y=ia, name=f"I^{al:g} f(数値積分)", line=dict(color=C1, width=3)))
    layout(fig, None, xlab="x", height=360, yrange=[-0.5, 8])
    with c[1]:
        show(fig)
    st.caption("数値積分は $(x-t)^{\\alpha-1}$ の特異性を重みとして扱う方法(scipy の `quad`, `weight=\"alg\"`)で計算している。")

    st.subheader("3. 指数法則とラプラス変換")
    st.markdown("$I^\\alpha f$ は $\\dfrac{t^{\\alpha-1}}{\\Gamma(\\alpha)}$ と $f$ の**合成積**である(② ラプラス変換 第2章「2. 合成積」)。"
                "$\\mathcal{L}\\left[\\dfrac{t^{\\alpha-1}}{\\Gamma(\\alpha)}\\right]=\\dfrac1{s^\\alpha}$ なので")
    st.latex(r"\mathcal{L}\left[I^\alpha f\right]=\frac{F(s)}{s^\alpha},\qquad I^\alpha I^\beta=I^{\alpha+\beta}")
    st.markdown("「$\\frac1s$ を掛ける = 1回積分する」の一般化で, $\\frac1{s^{1/2}}$ を2回掛けると $\\frac1s$, つまり $I^{1/2}I^{1/2}=I^1$。"
                "べき関数でも $I^{1/2}\\left(\\dfrac{2}{\\sqrt\\pi}\\sqrt x\\right)=\\dfrac{2}{\\sqrt\\pi}\\cdot\\dfrac{\\Gamma(3/2)}{\\Gamma(2)}x=x$ と確かめられる。")
    st.markdown("**分数階微分**  $0<\\alpha<1$ のとき, $D^\\alpha f=\\dfrac{d}{dx}I^{1-\\alpha}f$ と定める(リーマン・リュービル型)。"
                "$D^\\alpha I^\\alpha f=\\dfrac{d}{dx}I^{1}f=f$ なので, $D^\\alpha$ は $I^\\alpha$ の逆演算になる。"
                "たとえば $D^{1/2}x=\\dfrac{\\Gamma(2)}{\\Gamma(3/2)}x^{1/2}=\\dfrac{2}{\\sqrt\\pi}\\sqrt x$。"
                "一方 $D^{1/2}1=\\dfrac{1}{\\sqrt{\\pi x}}\\neq0$ で, 定数の微分が $0$ にならない点が通常の微分と違う。")

    st.subheader("4. アーベル積分方程式")
    st.markdown("$0<\\alpha<1$ とする。$f$ が与えられたとき, 次の式を満たす $\\varphi$ を求める問題を**アーベル積分方程式**という。")
    st.latex(r"\int_0^x\frac{\varphi(t)}{(x-t)^\alpha}\,dt=f(x)")
    st.markdown("左辺は $\\Gamma(1-\\alpha)\\,I^{1-\\alpha}\\varphi$ である。両辺に $I^\\alpha$ を作用させると, 指数法則で $I^\\alpha I^{1-\\alpha}=I^1$ となり")
    st.latex(r"\Gamma(1-\alpha)\int_0^x\varphi(t)\,dt=I^\alpha f(x)"
             r"\quad\Longrightarrow\quad\varphi(x)=\frac{1}{\Gamma(\alpha)\Gamma(1-\alpha)}\frac{d}{dx}\int_0^x\frac{f(t)}{(x-t)^{1-\alpha}}\,dt")
    st.markdown("ここで相補公式 $\\Gamma(\\alpha)\\Gamma(1-\\alpha)=\\dfrac{\\pi}{\\sin\\pi\\alpha}$ を使うと, **アーベルの解の公式**")
    st.latex(r"\varphi(x)=\frac{\sin\pi\alpha}{\pi}\,\frac{d}{dx}\int_0^x\frac{f(t)}{(x-t)^{1-\alpha}}\,dt")
    st.markdown("を得る。$f(x)=x^k$ なら, 2. の公式から $\\varphi(x)=\\dfrac{\\Gamma(k+1)}{\\Gamma(1-\\alpha)\\Gamma(k+\\alpha)}x^{k+\\alpha-1}$。"
                "下で $\\varphi$ を元の方程式の左辺に代入し, $f$ に戻ることを数値積分で確かめる。")
    c = st.columns([1, 2])
    a2 = c[0].slider("α(0 < α < 1)", 0.1, 0.9, 0.5, 0.05, key="ab_al")
    k2 = c[0].radio("f(x)", [0, 1, 2], index=1, format_func=lambda k: ["1", "x", "x²"][k], horizontal=True, key="ab_k")
    coef = gamma(k2 + 1) / (gamma(1 - a2) * gamma(k2 + a2))
    p = k2 + a2 - 1
    c[0].latex(rf"\varphi(x)\approx{coef:.5f}\,x^{{{p:.2f}}}")
    if abs(a2 - 0.5) < 1e-9:
        c[0].latex([r"\varphi(x)=\frac{1}{\pi\sqrt x}", r"\varphi(x)=\frac{2}{\pi}\sqrt x", r"\varphi(x)=\frac{8}{3\pi}x^{3/2}"][k2])
    xv = np.linspace(0.1, 2, 20)
    back = np.array([quad(lambda t: coef, 0, x, weight="alg", wvar=(p, -a2))[0] for x in xv])
    err = float(np.max(np.abs(back - xv ** k2)))
    c[0].metric("代入して $f$ との差の最大", f"{err:.1e}")
    xf = np.linspace(0.005, 2, 400)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xf, y=coef * xf ** p, name="解 φ(x)", line=dict(color=C3, width=2)))
    fig.add_trace(go.Scatter(x=xf, y=xf ** k2, name="f(x)", line=dict(color=GRAY, width=6)))
    fig.add_trace(go.Scatter(x=xv, y=back, mode="markers", name="φ を代入した左辺(数値積分)", marker=dict(color=C2, size=8)))
    layout(fig, None, xlab="x", height=340, yrange=[0, 5])
    with c[1]:
        show(fig)

    st.subheader("5. 応用の紹介")
    st.markdown(r"""
- **等時曲線(タウトクロン問題)**  曲線に沿って高さ $h$ から滑り降りる時間は, 高さ $y$ までの弧長を $s(y)$ として
  $T(h)=\dfrac{1}{\sqrt{2g}}\displaystyle\int_0^h\frac{s'(y)}{\sqrt{h-y}}\,dy$。これは $\alpha=\frac12$ のアーベル方程式で,
  $T$ が $h$ によらない定数となる曲線を求めると $s'(y)=\dfrac{c}{\sqrt y}$ となり, 曲線は**サイクロイド**になる。アーベルが最初に扱ったのはこの種の問題である。
- **軸対称トモグラフィ(アーベル変換)**  軸対称な物体を横から透過して測ると, 投影 $F(y)=2\displaystyle\int_y^R\frac{f(r)\,r}{\sqrt{r^2-y^2}}\,dr$ が得られる。
  $r^2,\ y^2$ を変数にとると $\alpha=\frac12$ 型の方程式になり, 逆変換で内部の分布 $f(r)$ を求められる(プラズマや炎の計測)。
- **粘弾性**  ばね($\sigma=E\varepsilon$)とダッシュポット($\sigma=\eta\dot\varepsilon$)の中間として $\sigma\propto D^\alpha\varepsilon$ という要素を考えると,
  クリープ(一定の力で伸び続ける)は $t^\alpha$ に, 応力緩和(一定の伸びで力が減る)は $t^{-\alpha}$ に比例する。
  ゴム・樹脂・アスファルトなど, 高分子材料のふるまいのモデルに使われる。
""")

    st.subheader("6. 歴史")
    st.markdown(r"""
| 年 | できごと |
|---|---|
| 1673 | ホイヘンス(C. Huygens)が『振子時計』で, サイクロイドが等時曲線であることを示す |
| 1695 | ライプニッツ(G. W. Leibniz)とロピタル(G. de L'Hôpital)の手紙のやりとりで, $\frac12$ 階の微分が話題になる |
| 1823 | アーベル(N. H. Abel)が等時曲線の問題を一般化した論文(ノルウェー語)で, 積分方程式を解く。分数階の積分・微分の考えも使っている |
| 1826 | アーベルが同じ問題の解法を『クレレ誌』の第1巻(ドイツ語)に発表 |
| 1832 | リュービル(J. Liouville)が任意の階数の微分・積分の理論を発表し始める |
| 1847 | リーマン(B. Riemann)が学生時代に分数階の積分・微分の論文を書く(死後, 全集で公表) |
""")
    st.caption("アーベルの 1823 年の論文の分数階積分の考えは長く見過ごされていて, 近年あらためて紹介された(Podlubny ら, 2017)。")

    with st.expander("練習問題"):
        st.markdown("**問1** $I^{1/2}x^2$ を求めよ。")
        st.markdown("**問2** $I^{1/2}\\left(I^{1/2}1\\right)=I^1 1=x$ となることを, 2. の公式で確かめよ。")
        st.markdown("**問3** $\\displaystyle\\int_0^x\\frac{\\varphi(t)}{\\sqrt{x-t}}\\,dt=1$ を解け。")
        st.markdown("**問4** $\\displaystyle\\int_0^x\\frac{\\varphi(t)}{\\sqrt{x-t}}\\,dt=x^2$ を解け。")
        if st.toggle("解答・解説を表示", key="pr_sp_abel"):
            st.markdown("**答1** 2. の公式で $k=2$, $\\alpha=\\frac12$ とすると $\\dfrac{\\Gamma(3)}{\\Gamma(7/2)}x^{5/2}$。$\\Gamma\\left(\\frac72\\right)=\\frac52\\cdot\\frac32\\cdot\\frac12\\sqrt\\pi=\\frac{15}{8}\\sqrt\\pi$ より $\\dfrac{16}{15\\sqrt\\pi}x^{5/2}$。")
            st.markdown("**答2** $I^{1/2}1=\\dfrac{\\Gamma(1)}{\\Gamma(3/2)}x^{1/2}=\\dfrac2{\\sqrt\\pi}x^{1/2}$。"
                        "さらに $I^{1/2}x^{1/2}=\\dfrac{\\Gamma(3/2)}{\\Gamma(2)}x$ なので, $\\dfrac2{\\sqrt\\pi}\\cdot\\dfrac{\\sqrt\\pi}{2}x=x$。")
            st.markdown("**答3** 4. の $f(x)=x^k$ の場合の解の公式で $\\alpha=\\frac12$, $k=0$:$\\varphi(x)=\\dfrac{\\Gamma(1)}{\\Gamma(1/2)\\Gamma(1/2)}x^{-1/2}=\\dfrac{1}{\\pi\\sqrt x}$。"
                        "(確かめ:$\\displaystyle\\int_0^x\\frac{dt}{\\pi\\sqrt t\\sqrt{x-t}}=\\frac{B(1/2,1/2)}{\\pi}=1$。)")
            st.markdown("**答4** 同じ公式で $\\alpha=\\frac12$, $k=2$:$\\varphi(x)=\\dfrac{\\Gamma(3)}{\\Gamma(1/2)\\Gamma(5/2)}x^{3/2}=\\dfrac{2}{\\sqrt\\pi\\cdot\\frac34\\sqrt\\pi}x^{3/2}=\\dfrac{8}{3\\pi}x^{3/2}$。")

    from topics.fourier_apps import refs
    from topics.fourier_kernels import page_refs
    page_refs([("abel1826", "アーベル積分方程式(等時曲線の一般化)の解法。"), ("podlubny2017", "アーベルの 1823 年の論文と分数階積分の起源(英訳つき)。"),
               ("ross1977", "分数階の微分・積分の歴史(1695〜1900年)。"), ("samko1993", "分数階積分の標準的な専門書。")])
    refs([("Niels Henrik Abel and the birth of fractional calculus(arXiv:1802.05441)", "https://arxiv.org/abs/1802.05441",
           "アーベルの 1823 年・1826 年の論文の英訳つきの解説(英語)"),
          ("Fractional Calculus: Integral and Differential Equations of Fractional Order(arXiv:0805.3823)", "https://arxiv.org/abs/0805.3823",
           "分数階積分とアーベル積分方程式の講義ノート(英語)")])
