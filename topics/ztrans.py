"""③ フーリエ解析 第3章 5+. z 変換とディジタルフィルタ

離散時間の信号 x_n(n = 0, 1, 2, …)に対するラプラス変換の役目をする変換。
規約:X(z) = Σ_{n≥0} x_n z^{-n}(片側 z 変換)。単位円 z = e^{iω} の上の値が離散時間フーリエ変換。
"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy import signal

from common import C1, C2, C3, C4, GRAY, layout, show
from topics.dft import stem
from topics.fourier_kernels import page_refs

PI = np.pi


# ------------------------------------------------------------
# フィルタの係数 H(z) = B(z⁻¹)/A(z⁻¹)
# ------------------------------------------------------------
def filter_coef(kind, N, a, r, th):
    if kind == "ma":           # 移動平均:y_n = (x_n + … + x_{n-N+1})/N
        return np.ones(N) / N, np.array([1.0])
    if kind == "exp":          # 指数平滑:y_n = a y_{n-1} + (1-a) x_n
        return np.array([1 - a]), np.array([1.0, -a])
    # 共振(2次):極 r e^{±iθ}, 零点 ±1
    g = (1 - r) * np.sqrt(1 - 2 * r * np.cos(2 * th) + r * r) / max(abs(2 * np.sin(th)), 1e-9)   # ピークのゲインを 1 程度に
    return g * np.array([1.0, 0.0, -1.0]), np.array([1.0, -2 * r * np.cos(th), r * r])


def pz(b, a):
    """零点と極(z 平面)。H(z) = Σ b_k z^{-k} / Σ a_k z^{-k} の分母・分子に z^m を掛けて求める"""
    m = max(len(b), len(a))
    bb = np.concatenate([b, np.zeros(m - len(b))])
    aa = np.concatenate([a, np.zeros(m - len(a))])
    return np.roots(bb) if np.any(bb[1:]) or len(bb) > 1 else np.array([]), np.roots(aa)


FILTERS = {
    "移動平均(N 点)": "ma",
    "指数平滑(1次の IIR)": "exp",
    "共振(2次の IIR)": "res",
}


def tab_ztrans():
    st.info("ラプラス変換が連続時間の信号 $f(t)$ と微分方程式の道具なら, **z 変換**は離散時間の信号 $x_n$(サンプル列)と"
            "**差分方程式**(漸化式)の道具である。$z=e^{i\\omega}$ と置くと離散時間フーリエ変換になり, "
            "ディジタルフィルタの周波数特性がわかる。")

    # ---------- 1. 定義 ----------
    st.subheader("1. 定義と基本的な変換")
    st.markdown("数列 $x_0,x_1,x_2,\\dots$($n<0$ では $x_n=0$ とする)に対して")
    st.latex(r"X(z)=\mathcal Z[x_n]=\sum_{n=0}^{\infty}x_nz^{-n}=x_0+\frac{x_1}{z}+\frac{x_2}{z^2}+\cdots")
    st.markdown("を $x_n$ の **z 変換**という。$|x_n|\\le MR^n$ となる定数 $M,R$ があれば, $|z|>R$ で級数は絶対収束する"
                "(この範囲を**収束領域**という)。")
    st.markdown("| $x_n$ | $X(z)$ | 収束領域 |\n|---|---|---|\n"
                "| $\\delta_n$($n=0$ で $1$, ほかは $0$) | $1$ | すべての $z$ |\n"
                "| $1$(単位ステップ) | $\\dfrac{z}{z-1}$ | $\\lvert z\\rvert>1$ |\n"
                "| $a^n$ | $\\dfrac{z}{z-a}$ | $\\lvert z\\rvert>\\lvert a\\rvert$ |\n"
                "| $n$ | $\\dfrac{z}{(z-1)^2}$ | $\\lvert z\\rvert>1$ |\n"
                "| $na^n$ | $\\dfrac{az}{(z-a)^2}$ | $\\lvert z\\rvert>\\lvert a\\rvert$ |\n"
                "| $\\cos\\omega n$ | $\\dfrac{z(z-\\cos\\omega)}{z^2-2z\\cos\\omega+1}$ | $\\lvert z\\rvert>1$ |\n"
                "| $\\sin\\omega n$ | $\\dfrac{z\\sin\\omega}{z^2-2z\\cos\\omega+1}$ | $\\lvert z\\rvert>1$ |")
    with st.expander("$a^n$ の z 変換の求め方(等比級数)"):
        st.latex(r"\sum_{n=0}^{\infty}a^nz^{-n}=\sum_{n=0}^{\infty}\left(\frac az\right)^n=\frac{1}{1-\frac az}=\frac{z}{z-a}\qquad\left(\left|\frac az\right|<1\right)")
        st.caption("$a=1$ とすると単位ステップの変換, $a=e^{i\\omega}$ として実部・虚部をとると $\\cos\\omega n$, $\\sin\\omega n$ の変換が得られる。")

    st.markdown("**ラプラス変換・フーリエ変換との関係**")
    st.markdown("- 連続時間の信号 $f(t)$ を時間間隔 $T$ でサンプリングした $x_n=f(nT)$ に対して, $z=e^{sT}$ と置くと, "
                "$X(e^{sT})=\\sum_n f(nT)e^{-snT}$ はラプラス変換の積分を和に置きかえたものになる。"
                "$s$ 平面の左半平面($\\mathrm{Re}\\,s<0$)は, $z$ 平面の**単位円の内部**($|z|<1$)に移る。\n"
                "- 単位円の上 $z=e^{i\\omega}$($-\\pi<\\omega\\le\\pi$)では $X(e^{i\\omega})=\\sum_n x_ne^{-i\\omega n}$ となり, "
                "**離散時間フーリエ変換**になる($\\sum_n|x_n|<\\infty$ のとき)。長さ $N$ の数列なら, "
                "$\\omega=\\dfrac{2\\pi k}{N}$ での値が離散フーリエ変換 $X_k$ である。")

    # ---------- 2. 性質 ----------
    st.subheader("2. 性質")
    st.markdown("$\\mathcal Z[x_n]=X(z)$, $\\mathcal Z[y_n]=Y(z)$ とする。")
    st.latex(r"\text{線形性}:\ \mathcal Z[\alpha x_n+\beta y_n]=\alpha X(z)+\beta Y(z)")
    st.latex(r"\text{遅れ}:\ \mathcal Z[x_{n-k}]=z^{-k}X(z)\quad(n<0\ \text{で}\ x_n=0)")
    st.latex(r"\text{進み}:\ \mathcal Z[x_{n+1}]=zX(z)-zx_0")
    st.latex(r"\text{たたみ込み}:\ \mathcal Z\left[\sum_{k=0}^{n}x_ky_{n-k}\right]=X(z)Y(z)")
    st.latex(r"\text{初期値}:\ x_0=\lim_{z\to\infty}X(z),\qquad \text{最終値}:\ \lim_{n\to\infty}x_n=\lim_{z\to1}(z-1)X(z)")
    st.caption("最終値の公式は, $(z-1)X(z)$ の極がすべて単位円の内部にあるときだけ使える(ラプラス変換の最終値定理で「左半平面」だった条件が「単位円の内部」になる)。"
               "遅れの性質は, ラプラス変換の「$e^{-as}$ を掛けると $a$ だけ遅れる」に当たる($z^{-1}$ は1サンプルの遅れ)。")

    # ---------- 3. 逆変換と差分方程式 ----------
    st.subheader("3. 逆変換と差分方程式")
    st.markdown("**逆変換** $\\dfrac{X(z)}{z}$ を部分分数に分け, $z$ を掛けて表の形 $\\dfrac{z}{z-a}$ に直す。")
    st.latex(r"X(z)=\frac{z}{(z-1)\left(z-\frac12\right)}:\quad \frac{X(z)}{z}=\frac{2}{z-1}-\frac{2}{z-\frac12}"
             r"\ \Rightarrow\ x_n=2-2\left(\frac12\right)^n")
    st.caption("確かめ:$x_0=0=\\lim_{z\\to\\infty}X(z)$, $\\lim x_n=2=\\lim_{z\\to1}(z-1)X(z)=\\dfrac{1}{1-\\frac12}$。")
    st.markdown("**差分方程式** 漸化式の両辺を z 変換すると, $Y(z)$ の1次方程式になる(ラプラス変換で微分方程式を解くのと同じ流れ)。")
    st.latex(r"y_n-\frac12y_{n-1}=1\ (n\ge0),\ y_{-1}=0\ \Rightarrow\ \left(1-\frac12z^{-1}\right)Y(z)=\frac{z}{z-1}"
             r"\ \Rightarrow\ Y(z)=\frac{z^2}{(z-1)\left(z-\frac12\right)}")
    st.latex(r"\frac{Y(z)}{z}=\frac{2}{z-1}-\frac{1}{z-\frac12}\ \Rightarrow\ y_n=2-\left(\frac12\right)^n")
    n = np.arange(0, 13)
    yv = np.zeros(13)
    for k in n:
        yv[k] = 0.5 * (yv[k - 1] if k else 0) + 1
    fig = stem(n, yv, "漸化式で計算した y_n", C1)
    fig.add_trace(go.Scatter(x=n, y=2 - 0.5 ** n, mode="lines", line=dict(color=C2, dash="dot"), name="z 変換で求めた式 2 − (1/2)ⁿ"))
    layout(fig, xlab="n", ylab="y_n", height=300)
    show(fig)

    # ---------- 4. 伝達関数とディジタルフィルタ ----------
    st.subheader("4. 伝達関数とディジタルフィルタ")
    st.markdown("入力 $x_n$ と出力 $y_n$ が定数係数の差分方程式")
    st.latex(r"y_n+a_1y_{n-1}+\cdots+a_my_{n-m}=b_0x_n+b_1x_{n-1}+\cdots+b_lx_{n-l}")
    st.markdown("で結ばれるとき(初期値は $0$), **伝達関数**は")
    st.latex(r"H(z)=\frac{Y(z)}{X(z)}=\frac{b_0+b_1z^{-1}+\cdots+b_lz^{-l}}{1+a_1z^{-1}+\cdots+a_mz^{-m}}")
    st.markdown("である。$h_n=\\mathcal Z^{-1}[H(z)]$ は入力 $\\delta_n$ に対する出力(**インパルス応答**)で, 出力は $y_n=\\sum_k h_kx_{n-k}$(たたみ込み)。")
    st.markdown("- **安定性**:$H(z)$ の極(既約にしたときの分母 $=0$ の根)が**すべて単位円の内部**にあれば安定"
                "($h_n$ は $p^n$($p$ は極)の形の項の和なので, $|p|<1$ なら減衰する)。\n"
                "- **周波数特性**:安定な系に $x_n=e^{i\\omega n}$ を入れると, 十分時間がたった後の出力は $H(e^{i\\omega})e^{i\\omega n}$。"
                "$|H(e^{i\\omega})|$ が**ゲイン**で, $\\omega=\\pi$ がナイキスト周波数(サンプリング周波数の半分)に当たる。\n"
                "- $a_1=\\cdots=a_m=0$(過去の出力を使わない)のものを **FIR フィルタ**, 使うものを **IIR フィルタ**という。")

    c = st.columns(4)
    fname = c[0].radio("フィルタ", list(FILTERS), key="zt_filt")
    kind = FILTERS[fname]
    N, a, r, th = 4, 0.8, 0.9, PI / 4
    if kind == "ma":
        N = c[1].slider("N(平均する点数)", 2, 10, 4, 1, key="zt_N")
        st.latex(rf"y_n=\frac{{1}}{{{N}}}\left(x_n+x_{{n-1}}+\cdots+x_{{n-{N - 1}}}\right),\qquad "
                 rf"H(z)=\frac{{1}}{{{N}}}\sum_{{k=0}}^{{{N - 1}}}z^{{-k}}=\frac{{1}}{{{N}}}\cdot\frac{{1-z^{{-{N}}}}}{{1-z^{{-1}}}}")
    elif kind == "exp":
        a = c[1].slider("a", -0.95, 0.95, 0.8, 0.05, key="zt_a")
        st.latex(r"y_n=ay_{n-1}+(1-a)x_n,\qquad H(z)=\frac{1-a}{1-az^{-1}}=\frac{(1-a)z}{z-a}")
    else:
        r = c[1].slider("極の大きさ r", 0.5, 1.05, 0.9, 0.01, key="zt_r")
        th = c[2].slider("極の角度 θ(× π)", 0.05, 0.95, 0.25, 0.05, key="zt_th") * PI
        st.latex(r"H(z)=g\,\frac{1-z^{-2}}{1-2r\cos\theta\,z^{-1}+r^2z^{-2}}\qquad(\text{極 } re^{\pm i\theta},\ \text{零点 } \pm1)")
    b, aa = filter_coef(kind, N, a, r, th)
    zeros, poles = pz(b, aa)
    stable = bool(np.all(np.abs(poles) < 1 - 1e-12))

    c1, c2 = st.columns(2)
    with c1:
        t = np.linspace(0, 2 * PI, 300)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=np.cos(t), y=np.sin(t), mode="lines", line=dict(color=GRAY, dash="dot"), name="単位円"))
        if len(zeros):
            fig.add_trace(go.Scatter(x=zeros.real, y=zeros.imag, mode="markers", name="零点",
                                     marker=dict(symbol="circle-open", size=12, color=C3, line=dict(width=2))))
        fig.add_trace(go.Scatter(x=poles.real, y=poles.imag, mode="markers", name="極",
                                 marker=dict(symbol="x", size=12, color=C2 if not stable else C1)))
        st.markdown("**$z$ 平面の極と零点**")
        layout(fig, xlab="Re z", ylab="Im z", height=360, equal=True, xrange=(-1.4, 1.4), yrange=(-1.4, 1.4))
        show(fig)
    with c2:
        w, Hw = signal.freqz(b, aa, worN=512)
        fig = go.Figure(go.Scatter(x=w / PI, y=np.abs(Hw), mode="lines", line=dict(color=C1, width=2.5), name="|H(e^{iω})|"))
        st.markdown("**ゲイン** $|H(e^{i\\omega})|$")
        layout(fig, xlab="ω / π(1 がナイキスト周波数)", height=360, legend=False)
        show(fig)
    if kind == "ma":
        st.caption(f"移動平均は FIR フィルタで, 極は原点だけ(つねに安定)。零点は単位円上の $z=e^{{2\\pi ik/{N}}}$($k=1,\\dots,{N - 1}$)で, "
                   f"$\\omega=\\dfrac{{2\\pi k}}{{{N}}}$ の成分を完全に消す。高い周波数を弱める**低域通過フィルタ**である。")
    elif kind == "exp":
        st.caption(("$a>0$ なら低域通過, $a<0$ なら高い周波数を強めるフィルタになる。" if abs(a) > 1e-9 else "")
                   + "極は $z=a$ だけで, $|a|<1$ なので安定。$a$ を $1$ に近づけるほど, なめらかになるが反応が遅くなる"
                   "(連続時間の1次遅れ系 $\\dfrac{1}{Ts+1}$ に当たる)。")
    else:
        if stable:
            st.caption(f"極 $re^{{\\pm i\\theta}}$ に近い角周波数 $\\omega\\approx\\theta={th / PI:.2f}\\pi$ の成分だけを強く通す(**帯域通過フィルタ**)。"
                       "$r$ を $1$ に近づけるほど鋭くなる。")
        else:
            st.warning(f"$r={r:g}\\ge1$:極が単位円の上か外にあるので**不安定**。インパルス応答が減衰しない"
                       + ("(増え続ける)。" if r > 1 else "(振動し続ける)。") + "この場合, 上のゲインの図は定常状態の意味をもたない。")

    nn = np.arange(0, 40)
    imp = np.zeros(40)
    imp[0] = 1
    h = signal.lfilter(b, aa, imp)
    fig = stem(nn, np.clip(h, -5, 5), "インパルス応答 h_n", C1)
    st.markdown("**インパルス応答** $h_n$($\\pm5$ を超える値は切って表示)")
    layout(fig, xlab="n", height=280, legend=False)
    show(fig)

    st.markdown("**雑音の入ったデータに使う**")
    rng = np.random.default_rng(1)
    m = np.arange(200)
    clean = np.sin(2 * PI * m / 50)
    noisy = clean + 0.4 * rng.standard_normal(200)
    out = signal.lfilter(b, aa, noisy)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=m, y=noisy, mode="lines", line=dict(color=GRAY, width=1), name="入力(正弦波 + 雑音)"))
    fig.add_trace(go.Scatter(x=m, y=clean, mode="lines", line=dict(color=C3, dash="dot"), name="もとの正弦波(周期 50)"))
    fig.add_trace(go.Scatter(x=m, y=np.clip(out, -5, 5), mode="lines", line=dict(color=C2, width=2.5), name="フィルタの出力"))
    layout(fig, xlab="n", height=320)
    show(fig)
    note = "周期 $50$ の正弦波の角周波数は $\\omega=\\dfrac{2\\pi}{50}=0.04\\pi$。"
    if kind == "res" and not stable:
        note += "このフィルタは不安定なので, 出力は意味のある信号にならない。"
    elif kind == "res":
        g0 = abs(signal.freqz(b, aa, worN=[0.04 * PI])[1][0])
        note += (f"このフィルタが強く通すのは $\\omega\\approx{th / PI:.2f}\\pi$ の付近で, $\\omega=0.04\\pi$ でのゲインは約 ${g0:.2f}$ である。"
                 "$\\theta$ が $0.04\\pi$ から離れていると, もとの正弦波はほとんど通らず, $\\theta$ の付近の雑音だけが残る。"
                 "$\\theta$ を $0.05\\pi$ にすると正弦波が取り出される。")
    elif kind == "exp" and a < -1e-9:
        note += "$a<0$ では高い周波数が強められるので, 雑音はかえって大きくなる。"
    elif kind == "exp" and abs(a) < 1e-9:
        note += "$a=0$ では $y_n=x_n$ なので, 出力は入力と同じである。"
    else:
        note += "低域通過フィルタなので雑音(高い周波数の成分)が弱まり, 出力は少し遅れて現れる(位相の遅れ)。"
    st.caption(note)

    # ---------- 5. 学科別の例 ----------
    st.subheader("5. 学科別の例")
    tabs = st.tabs(["機械", "電気", "化学", "都市"])
    with tabs[0]:
        st.markdown("**センサの値をなめらかにする**:加速度センサや回転数を一定時間ごとに読み取ると, 値は雑音を含む。"
                    "マイコンでは, 直前の $N$ 個の平均(移動平均)や $y_n=ay_{n-1}+(1-a)x_n$(指数平滑)で雑音を減らしてから制御に使う。"
                    "サンプリング周期 $T$ のとき, 指数平滑の時定数は約 $\\dfrac{T}{1-a}$(例:$T=10\\ \\mathrm{ms}$, $a=0.9$ なら約 $0.1\\ \\mathrm{s}$)。")
    with tabs[1]:
        st.markdown("**ディジタルフィルタ**:音声や電源の波形をサンプリングし, 差分方程式で計算するフィルタ。"
                    "例えばサンプリング周波数 $f_s=1\\ \\mathrm{kHz}$ で $3$ 点の移動平均を使うと, 零点 $\\omega=\\dfrac{2\\pi}{3}$ に当たる "
                    "$\\dfrac{f_s}{3}\\approx333\\ \\mathrm{Hz}$ の成分が完全に消える。電源雑音($50\\ \\mathrm{Hz}$ や $60\\ \\mathrm{Hz}$)を消すフィルタも, "
                    "零点をその周波数に置いて設計する。")
    with tabs[2]:
        st.markdown("**回分操作のくり返し**:槽の液のうち割合 $\\rho$ を, 濃度 $c_{\\mathrm{in}}$ の新しい液と入れかえる操作をくり返す。")
        st.latex(r"c_n=(1-\rho)c_{n-1}+\rho\,c_{\mathrm{in}}\ \Rightarrow\ c_n=c_{\mathrm{in}}+(c_0-c_{\mathrm{in}})(1-\rho)^n")
        st.markdown("指数平滑と同じ形の差分方程式で, 極 $1-\\rho$ が単位円の内部にあるので $c_n\\to c_{\\mathrm{in}}$。"
                    "例えば $\\rho=0.2$ なら, 初めの差は $10$ 回で $0.8^{10}\\approx0.11$ 倍になる。")
    with tabs[3]:
        st.markdown("**積立とローンの返済**:月利 $r$ で, 毎月 $d$ 円を積み立てると, 残高 $y_n$ は $y_n=(1+r)y_{n-1}+d$ をみたす。"
                    "極 $1+r$ は単位円の外にあるので, 残高は増え続ける(不安定な系と同じ形)。")
        st.latex(r"Y(z)=\frac{d\,z^2}{(z-1)(z-1-r)}\ \Rightarrow\ y_n=\frac{d}{r}\left\{(1+r)^{n+1}-1\right\}\quad(y_{-1}=0)")
        st.markdown("ローンの返済(借入 $P$, 毎月 $d$ を返す)は $y_n=(1+r)y_{n-1}-d$, $y_0=P$ で, 同じ方法で残高の式が得られる。"
                    "道路の交通量の観測値の移動平均(日ごとの変動をならす)も, 都市計画でよく使われる FIR フィルタである。")

    # ---------- 練習問題 ----------
    with st.expander("練習問題"):
        st.markdown("**問1** $x_n=3\\left(\\dfrac12\\right)^n\\ (n\\ge0)$ の z 変換を求めよ。")
        st.markdown("**問2** $X(z)=\\dfrac{z}{(z-1)(z-\\frac13)}$ の逆 z 変換 $x_n\\ (n\\ge0)$ を求めよ。")
        st.markdown("**問3** 差分方程式 $y_n=\\dfrac12y_{n-1}+x_n$ の伝達関数 $H(z)$ を求め, 安定かどうかを答えよ。")
        st.markdown("**問4** 2点の移動平均 $y_n=\\dfrac12(x_n+x_{n-1})$ の, $\\omega=\\dfrac\\pi2$ でのゲイン $|H(e^{i\\omega})|$ を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_ztrans"):
            st.markdown("**答1**")
            st.latex(r"\mathcal Z\left[3\left(\frac12\right)^n\right]=\frac{3z}{z-\frac12}=\frac{6z}{2z-1}\quad\left(|z|>\frac12\right)")
            st.markdown("**答2** $\\dfrac{X(z)}{z}=\\dfrac{1}{(z-1)(z-\\frac13)}=\\dfrac{\\frac32}{z-1}-\\dfrac{\\frac32}{z-\\frac13}$ より")
            st.latex(r"x_n=\frac32-\frac32\left(\frac13\right)^n")
            st.markdown("**答3** 両辺を z 変換して $Y=\\dfrac12z^{-1}Y+X$ より")
            st.latex(r"H(z)=\frac{1}{1-\frac12z^{-1}}=\frac{z}{z-\frac12}")
            st.markdown("極 $z=\\dfrac12$ は単位円の内部にあるので安定。"
                        "(インパルス応答は $h_n=\\left(\\dfrac12\\right)^n\\ (n\\ge0)$ で, $\\displaystyle\\sum_{n=0}^{\\infty}|h_n|=2$ は有限。)")
            st.markdown("**答4** $H(z)=\\dfrac12(1+z^{-1})$ より $H(e^{i\\omega})=\\dfrac12(1+e^{-i\\omega})=e^{-i\\omega/2}\\cos\\dfrac\\omega2$。")
            st.latex(r"\left|H\left(e^{i\pi/2}\right)\right|=\cos\frac\pi4=\frac{\sqrt2}{2}")

    # ---------- 歴史 ----------
    with st.expander("歴史"):
        st.markdown("- 数列を $\\sum x_nz^{-n}$ のような級数でまとめる考え方は, 確率論の**母関数**として, ド・モアブルやラプラス(18〜19世紀)の時代から使われていた。\n"
                    "- 1940年代, レーダーの追尾などに使うサンプル値制御系(一定時間ごとにだけ信号を使う制御)の研究の中で, "
                    "フレヴィッチ(W. Hurewicz)らが母関数の方法で差分方程式を扱った。\n"
                    "- 1952年, コロンビア大学のラガッツィーニ(J. R. Ragazzini)とザデー(L. A. Zadeh)がサンプル値系の解析を体系化し, "
                    "**z 変換**という名前が使われるようになった。")

    page_refs([("kiya1997", "第3章:z 変換とシステムの伝達関数(安定性, 周波数特性), 第6章:ディジタルフィルタ。"),
               ("uenohara2015", "第III部:ラプラス変換と z 変換。"),
               ("oshita1983", "ラプラス変換の演習書。z 変換と比べながら読むとよい(連続時間の対応物)。"),
               ("ragazzini1952", "サンプル値系の解析と z 変換の体系化。")])
