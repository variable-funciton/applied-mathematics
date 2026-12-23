"""② ラプラス変換 第2章 3+:制御への応用
- tab_response():ブロック線図と過渡応答・定常値(初期値定理・最終値定理, 定常偏差)
- tab_freq_stability():周波数応答(ベクトル軌跡・ボード線図)と安定判別(ラウス・フルビッツ, ナイキストの簡易判定)
"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from scipy import signal

from common import C1, C2, C3, C4, GRAY, layout, show


# ============================================================
# 共通の道具
# ============================================================
def poly_tex(c, var="s"):
    """係数リスト(高次から)→ TeX(係数は小数でも可)"""
    n = len(c) - 1
    out = ""
    for k, a in enumerate(c):
        p = n - k
        if abs(a) < 1e-12:
            continue
        m = abs(a)
        ms = f"{m:g}"
        body = "" if p == 0 else (var if p == 1 else f"{var}^{p}")
        coef = ms if (p == 0 or abs(m - 1) > 1e-12) else ""
        out += ("-" if a < 0 else ("+" if out else "")) + coef + body
    return out or "0"


def step_resp(num, den, t):
    """伝達関数 num/den のステップ応答(scipy)"""
    _, y = signal.step(signal.lti(num, den), T=t)
    return y


def closed_loop(num, den, K=1.0):
    """単位フィードバック(負帰還)の閉ループ伝達関数 KG/(1+KG) の (分子, 分母)"""
    n = K * np.asarray(num, float)
    d = np.asarray(den, float)
    m = max(len(n), len(d))
    n2 = np.concatenate([np.zeros(m - len(n)), n])
    d2 = np.concatenate([np.zeros(m - len(d)), d])
    return np.trim_zeros(n2, "f"), d2 + n2


def routh_table(c):
    """ラウス表(係数は高次から, c[0] > 0)。0 が先頭に来たら小さな ε で置きかえる"""
    c = [float(x) for x in c]
    n = len(c) - 1
    rows = [c[0::2], c[1::2]]
    w = len(rows[0])
    rows = [r + [0.0] * (w - len(r)) for r in rows]
    for _ in range(n - 1):
        a, b = rows[-2], rows[-1]
        piv = b[0] if abs(b[0]) > 1e-12 else 1e-9
        new = [(piv * a[k + 1] - a[0] * b[k + 1]) / piv for k in range(w - 1)] + [0.0]
        rows.append(new)
    return rows[:n + 1]


def block_diagram(G="G(s)", H="H(s)", left="R(s)", right="Y(s)", feedback=True, title=None):
    """フィードバック結合のブロック線図(plotly の図形)"""
    fig = go.Figure()
    box = dict(type="rect", line=dict(color=C1, width=2), fillcolor="rgba(31,119,180,0.08)")
    fig.add_shape(x0=3.2, x1=5.8, y0=-0.5, y1=0.5, **box)
    fig.add_annotation(x=4.5, y=0, text=G, showarrow=False, font=dict(size=18))
    arrows = [((0.3, 0), (1.6, 0)), ((2.4, 0), (3.2, 0)), ((5.8, 0), (8.6, 0))]
    if feedback:
        fig.add_shape(type="circle", x0=1.6, x1=2.4, y0=-0.4, y1=0.4, line=dict(color="black", width=1.5))
        fig.add_annotation(x=1.35, y=0.45, text="<b>+</b>", showarrow=False, font=dict(size=18))
        fig.add_annotation(x=1.65, y=-0.95, text="<b>−</b>", showarrow=False, font=dict(size=22))
        fig.add_shape(x0=3.2, x1=5.8, y0=-2.2, y1=-1.2, **box)
        fig.add_annotation(x=4.5, y=-1.7, text=H, showarrow=False, font=dict(size=18))
        fig.add_shape(type="line", x0=7.2, x1=7.2, y0=0, y1=-1.7, line=dict(color="black"))
        fig.add_shape(type="line", x0=7.2, x1=5.8, y0=-1.7, y1=-1.7, line=dict(color="black"))
        fig.add_shape(type="line", x0=3.2, x1=2.0, y0=-1.7, y1=-1.7, line=dict(color="black"))
        arrows.append(((2.0, -1.7), (2.0, -0.4)))
        fig.add_annotation(x=2.8, y=0.35, text="E(s)", showarrow=False, font=dict(size=14, color=GRAY))
        fig.add_annotation(x=7.2, y=0, text="●", showarrow=False, font=dict(size=9))
    else:
        arrows[0] = ((0.3, 0), (3.2, 0))
        arrows.pop(1)
    for (x0, y0), (x1, y1) in arrows:
        fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=2, arrowsize=1.2, arrowwidth=1.5, text="")
    fig.add_annotation(x=0.3, y=0.4, text=left, showarrow=False, xanchor="left", font=dict(size=15))
    fig.add_annotation(x=8.6, y=0.4, text=right, showarrow=False, xanchor="right", font=dict(size=15))
    fig.update_xaxes(visible=False, range=[0, 9])
    fig.update_yaxes(visible=False, range=[-2.6, 1.0], scaleanchor="x")
    layout(fig, title=title, height=300 if feedback else 170, legend=False)
    return fig


# ============================================================
# 3+. ブロック線図と過渡応答・定常値
# ============================================================
PLANTS = {
    "1次遅れ  1/(Ts+1)": "lag",
    "積分つき 1/(s(Ts+1))": "int",
}


def tab_response():
    st.info("伝達関数を組み合わせて系(システム)を作り, ステップ入力に対する出力の変化(**過渡応答**)と, "
            "十分時間がたった後の値(**定常値**)を調べる。定常値は, 時間の関数に戻さなくても $s$ の世界だけで求められる"
            "(**最終値定理**)。")

    # ---------- 1. ブロック線図 ----------
    st.subheader("1. ブロック線図")
    st.markdown("信号の流れを, 伝達関数の箱と矢印で表した図を**ブロック線図**という。使う記号は3つである。\n\n"
                "| 記号 | 意味 |\n|---|---|\n"
                "| 箱 $G(s)$ | 入力 $X(s)$ を $G(s)X(s)$ にして出す(**伝達要素**) |\n"
                "| 丸 ○ と $+$, $-$ | 入ってくる信号を符号つきで足す(**加え合わせ点**) |\n"
                "| 黒丸 ● | 同じ信号を2つに分ける(**引き出し点**) |")
    st.markdown("**等価変換**(箱をまとめる規則)")
    st.latex(r"\text{直列}:\ G_1G_2,\qquad \text{並列}:\ G_1\pm G_2")
    st.latex(r"\text{フィードバック(負帰還)}:\ \frac{Y(s)}{R(s)}=\frac{G(s)}{1+G(s)H(s)}")
    show(block_diagram(title="フィードバック結合(負帰還)"))
    with st.expander("フィードバック結合の式の導き方"):
        st.markdown("加え合わせ点の出力(偏差)を $E(s)$ とすると, 図から次の2式が読める。")
        st.latex(r"E=R-HY,\qquad Y=GE")
        st.markdown("$E$ を消去すると $Y=G(R-HY)$, つまり $(1+GH)Y=GR$ である。よって")
        st.latex(r"\frac{Y(s)}{R(s)}=\frac{G(s)}{1+G(s)H(s)}")
        st.caption("加え合わせ点の符号が $+$(正帰還)なら, 分母は $1-GH$ になる。")

    # ---------- 2. 1次遅れと2次系のステップ応答 ----------
    st.subheader("2. 1次遅れ系と2次系のステップ応答")
    st.markdown("ステップ入力 $u(t)$(ラプラス変換は $\\dfrac1s$)を入れたときの出力を**ステップ応答**(**インディシャル応答**)という。")
    st.latex(r"\text{1次遅れ系}\ G(s)=\frac{K}{Ts+1}:\quad y(t)=K\left(1-e^{-t/T}\right)")
    st.latex(r"\text{2次系}\ G(s)=\frac{\omega_n^2}{s^2+2\zeta\omega_n s+\omega_n^2}\ (0<\zeta<1):\quad "
             r"y(t)=1-\frac{e^{-\zeta\omega_n t}}{\sqrt{1-\zeta^2}}\sin\left(\omega_d t+\varphi\right)")
    st.latex(r"\text{ただし}\quad \omega_d=\omega_n\sqrt{1-\zeta^2},\qquad \cos\varphi=\zeta\quad(0<\varphi<\tfrac{\pi}{2})")
    c = st.columns(4)
    K = c[0].slider("K(1次遅れ)", 0.5, 3.0, 1.0, 0.5, key="cr_K")
    T = c[1].slider("T(時定数)", 0.2, 3.0, 1.0, 0.1, key="cr_T")
    z = c[2].slider("ζ(減衰比)", 0.05, 2.0, 0.3, 0.05, key="cr_z")
    wn = c[3].slider("ωₙ(固有角周波数)", 0.5, 4.0, 2.0, 0.5, key="cr_wn")
    t = np.linspace(0, 12, 1201)
    y1 = K * (1 - np.exp(-t / T))
    y2 = step_resp([wn ** 2], [1, 2 * z * wn, wn ** 2], t)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=y1, mode="lines", line=dict(color=C1, width=2.5), name="1次遅れ系"))
    fig.add_trace(go.Scatter(x=t, y=y2, mode="lines", line=dict(color=C2, width=2.5), name="2次系"))
    fig.add_trace(go.Scatter(x=[T], y=[K * (1 - np.exp(-1))], mode="markers", marker=dict(color=C1, size=9),
                             name="t = T(最終値の約 63 %)"))
    fig.add_hline(y=K, line=dict(color=C1, dash="dot"))
    fig.add_hline(y=1, line=dict(color=C2, dash="dot"))
    layout(fig, xlab="t", ylab="y(t)", height=380)
    show(fig)
    if z < 1:
        Mp = np.exp(-np.pi * z / np.sqrt(1 - z * z))
        st.write(f"2次系:$\\zeta={z:g}<1$ なので振動しながら $1$ に近づく。行き過ぎ量 "
                 f"$e^{{-\\pi\\zeta/\\sqrt{{1-\\zeta^2}}}}\\approx{Mp:.3f}$"
                 f"(最大値 $\\approx{1 + Mp:.3f}$, 時刻 $t=\\pi/\\omega_d\\approx{np.pi / (wn * np.sqrt(1 - z * z)):.2f}$)。")
    elif z == 1:
        st.write("2次系:$\\zeta=1$(臨界減衰)。振動せずに最も速く $1$ に近づく。")
    else:
        st.write(f"2次系:$\\zeta={z:g}>1$(過減衰)。振動せずにゆっくり $1$ に近づく。")
    st.caption("1次遅れ系は $t=T$ で最終値の $1-e^{-1}\\approx63\\ \\%$ に達する($T$ が応答の速さの目安)。"
               "2次系の $\\zeta$ が小さいほど大きく振動する(極 $-\\zeta\\omega_n\\pm i\\omega_d$ が虚軸に近づく)。")

    # ---------- 3. 初期値定理・最終値定理 ----------
    st.subheader("3. 初期値定理と最終値定理")
    st.markdown("$f(t)$ と $f^{\\prime}(t)$ はラプラス変換できる(区分的に連続で指数位数)とし, $F(s)=\\mathcal L[f]$ とする。")
    st.latex(r"\textbf{初期値定理}:\quad f(+0)=\lim_{s\to\infty}sF(s)")
    st.latex(r"\textbf{最終値定理}:\quad \lim_{t\to\infty}f(t)=\lim_{s\to0}sF(s)")
    st.warning("最終値定理は, **$sF(s)$ の極がすべて左半平面(実部が負)にあるとき**に限って使える。"
               "この条件がないと, $f(t)$ が収束しないのに $\\lim_{s\\to0}sF(s)$ だけが求まってしまう。")
    st.markdown("**条件をみたさない例**")
    st.latex(r"f(t)=\sin t:\quad sF(s)=\frac{s}{s^2+1}\to0\ (s\to0)")
    st.markdown("だが, $\\sin t$ は収束しない(極 $\\pm i$ が虚軸上)。")
    st.latex(r"f(t)=e^{t}:\quad sF(s)=\frac{s}{s-1}\to0\ (s\to0)")
    st.markdown("だが, $e^{t}\\to\\infty$(極 $1$ が右半平面)。")
    with st.expander("なぜ成り立つか(微分法則から)"):
        st.markdown("微分法則 $\\mathcal L[f^{\\prime}]=sF(s)-f(0)$ の左辺は $\\displaystyle\\int_0^\\infty f^{\\prime}(t)e^{-st}dt$ である。")
        st.markdown("- $s\\to\\infty$ とすると $e^{-st}\\to0$ なので左辺 $\\to0$。よって $sF(s)\\to f(+0)$(初期値定理)。\n"
                    "- $s\\to0$ とすると左辺 $\\to\\displaystyle\\int_0^\\infty f^{\\prime}(t)dt=\\lim_{t\\to\\infty}f(t)-f(0)$。"
                    "よって $sF(s)\\to\\displaystyle\\lim_{t\\to\\infty}f(t)$(最終値定理)。")
        st.caption("どちらも極限と積分の順序を入れかえている。最終値定理では $f(t)$ が収束することが必要で, "
                   "有理関数の $F(s)$ なら「$sF(s)$ の極がすべて左半平面」がその条件になる。")

    # ---------- 4. フィードバック制御と定常偏差 ----------
    st.subheader("4. フィードバック制御と定常偏差")
    st.markdown("制御対象 $G(s)$ の前に比例ゲイン $K$ を置き, 出力を目標値 $R(s)$ にもどして比べる(単位フィードバック, $H=1$)。"
                "目標値と出力の差 $e(t)=r(t)-y(t)$ が**偏差**で, その最終値が**定常偏差**である。")
    st.latex(r"\frac{Y}{R}=\frac{KG}{1+KG},\qquad E=R-Y=\frac{1}{1+KG}R")
    st.latex(r"e_\infty=\lim_{s\to0}s\cdot\frac{1}{1+KG(s)}\cdot\frac1s=\lim_{s\to0}\frac{1}{1+KG(s)}")
    c = st.columns(3)
    pl = c[0].radio("制御対象 G(s)", list(PLANTS), key="cr_plant")
    Kp = c[1].slider("比例ゲイン K", 0.5, 10.0, 2.0, 0.5, key="cr_Kp")
    Tp = c[2].slider("時定数 T", 0.2, 2.0, 1.0, 0.1, key="cr_Tp")
    kind = PLANTS[pl]
    if kind == "lag":
        num, den = [1.0], [Tp, 1.0]
    else:
        num, den = [1.0], [Tp, 1.0, 0.0]
    n_cl, d_cl = closed_loop(num, den, Kp)
    t = np.linspace(0, 15, 1501)
    y = step_resp(n_cl, d_cl, t)
    show(block_diagram(G=f"K·G(s)", H="1", title=None))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=np.ones_like(t), mode="lines", line=dict(color=GRAY, dash="dash"), name="目標値 r = 1"))
    fig.add_trace(go.Scatter(x=t, y=y, mode="lines", line=dict(color=C2, width=2.5), name="出力 y(t)"))
    layout(fig, xlab="t", ylab="y(t)", height=340)
    show(fig)
    if kind == "lag":
        e_inf = 1 / (1 + Kp)
        st.latex(rf"\frac{{Y}}{{R}}=\frac{{K}}{{Ts+1+K}},\qquad e_\infty=\frac{{1}}{{1+K}}=\frac{{1}}{{1+{Kp:g}}}\approx{e_inf:.3f}")
        st.write(f"グラフの最終値 $\\approx{y[-1]:.3f}$, 理論値 $\\dfrac{{K}}{{1+K}}\\approx{1 - e_inf:.3f}$。"
                 "$K$ を大きくすると偏差は小さくなるが, $0$ にはならない(**定常偏差が残る**)。")
    else:
        st.latex(r"\frac{Y}{R}=\frac{K}{Ts^2+s+K},\qquad e_\infty=\lim_{s\to0}\frac{s(Ts+1)}{s(Ts+1)+K}=0")
        st.write(f"グラフの最終値 $\\approx{y[-1]:.3f}$。制御対象に積分要素 $\\dfrac1s$ があると, ステップ入力の定常偏差は $0$ になる。"
                 "ただし $K$ を大きくすると振動しやすくなる(閉ループの減衰比 $\\zeta=\\dfrac{1}{2\\sqrt{KT}}$ が小さくなる)。")
    st.caption("閉ループの極がすべて左半平面にあるので, ここでは最終値定理が使える(安定性は次の節「周波数応答と安定判別」)。")

    # ---------- 5. 学科別の例 ----------
    st.subheader("5. 学科別の例")
    tabs = st.tabs(["機械", "電気", "化学", "都市"])
    with tabs[0]:
        st.markdown("**ばね・ダンパー系**:質量 $m$, 減衰係数 $c$, ばね定数 $k$ の系に力 $f(t)$ を加える。")
        st.latex(r"m\ddot x+c\dot x+kx=f\ \Rightarrow\ G(s)=\frac{X(s)}{F(s)}=\frac{1}{ms^2+cs+k}")
        st.markdown("一定の力 $f=f_0$(ステップ)を加えたときの最終的な変位は $\\displaystyle\\lim_{s\\to0}s\\cdot G(s)\\frac{f_0}{s}=\\frac{f_0}{k}$"
                    "(フックの法則と一致)。$\\omega_n=\\sqrt{k/m}$, $\\zeta=\\dfrac{c}{2\\sqrt{mk}}$ である。"
                    "動きは「1+. ばね・ダンパーの振動」のアニメーションで見られる。")
    with tabs[1]:
        st.markdown("**RC 回路**:抵抗 $R$ とコンデンサ $C$ の直列回路に電圧 $v_i$ を加え, コンデンサの電圧 $v_o$ を出力とする。")
        st.latex(r"RC\,\dot v_o+v_o=v_i\ \Rightarrow\ G(s)=\frac{V_o(s)}{V_i(s)}=\frac{1}{RCs+1}")
        st.markdown("1次遅れ系で, 時定数は $T=RC$。例えば $R=10\\ \\mathrm{k\\Omega}$, $C=100\\ \\mu\\mathrm{F}$ なら $T=1\\ \\mathrm{s}$。"
                    "直流電圧 $E$ を加えると $v_o\\to E$(最終値定理で $G(0)E=E$)。")
    with tabs[2]:
        st.markdown("**完全混合槽**:体積 $V$ の槽に流量 $q$ で濃度 $c_i$ の液が入り, 同じ流量で出ていく。槽内の濃度を $c$ とする。")
        st.latex(r"V\dot c=q(c_i-c)\ \Rightarrow\ G(s)=\frac{C(s)}{C_i(s)}=\frac{1}{\frac Vq s+1}")
        st.markdown("1次遅れ系で, 時定数は滞留時間 $T=V/q$。例えば $V=2\\ \\mathrm{m^3}$, $q=0.5\\ \\mathrm{m^3/min}$ なら $T=4\\ \\mathrm{min}$ で, "
                    "入口の濃度を急に変えると約 $4$ 分で変化の $63\\ \\%$ に達する。")
    with tabs[3]:
        st.markdown("**水槽の水位**:断面積 $A$ の水槽に流量 $q_i$ で水が入り, 水位 $h$ に比例した流量 $h/R$($R$ は流出抵抗)で出ていく。")
        st.latex(r"A\dot h=q_i-\frac hR\ \Rightarrow\ G(s)=\frac{H(s)}{Q_i(s)}=\frac{R}{ARs+1}")
        st.markdown("流入量を一定値 $q_0$ にすると, 水位は $Rq_0$ に近づく(最終値定理で $G(0)q_0$)。"
                    "時定数 $AR$ が大きい(底面が広い, 出にくい)ほどゆっくり変化する。ダムや調整池の水位の考え方の基本である。")

    # ---------- 練習問題 ----------
    with st.expander("練習問題"):
        st.markdown("**問1** $G(s)=\\dfrac{2}{s+1}$, $H(s)=3$ の負帰還結合の伝達関数 $\\dfrac{Y(s)}{R(s)}$ を求めよ。")
        st.markdown("**問2** $Y(s)=\\dfrac{6}{s(s^2+3s+2)}$ のとき, $y(t)$ の最終値を求めよ。")
        st.markdown("**問3** $Y(s)=\\dfrac{1}{s(s^2+1)}$ のとき, $\\lim_{s\\to0}sY(s)$ を $y(t)$ の最終値としてよいか。")
        st.markdown("**問4** 制御対象 $G(s)=\\dfrac{1}{2s+1}$ を比例ゲイン $K=4$ で単位フィードバック制御する。単位ステップ入力の定常偏差を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_ctl_resp"):
            st.markdown("**答1**")
            st.latex(r"\frac{Y}{R}=\frac{\frac{2}{s+1}}{1+\frac{2}{s+1}\cdot3}=\frac{2}{s+1+6}=\frac{2}{s+7}")
            st.markdown("**答2** $sY(s)=\\dfrac{6}{(s+1)(s+2)}$ の極 $-1,-2$ は左半平面にあるので最終値定理が使える。")
            st.latex(r"\lim_{t\to\infty}y(t)=\lim_{s\to0}\frac{6}{(s+1)(s+2)}=3")
            st.markdown("**答3** よくない。$sY(s)=\\dfrac{1}{s^2+1}$ の極 $\\pm i$ が虚軸上にある。"
                        "実際 $y(t)=1-\\cos t$ は振動し続けて収束しない($\\lim_{s\\to0}sY(s)=1$ は平均の値にすぎない)。")
            st.markdown("**答4** 閉ループの特性方程式は $(2s+1)+4=0$ で, 極 $s=-\\dfrac52$ は左半平面にあるので最終値定理が使える。")
            st.latex(r"e_\infty=\lim_{s\to0}\frac{1}{1+\frac{4}{2s+1}}=\frac{1}{1+4}=\frac15")

    from topics.fourier_kernels import page_refs
    page_refs([("oshita1983", "第5章 §1:伝達関数とブロック線図, §2:時間応答。"),
               ("yano1996", "第2章 §5, §6:単位関数・デルタ関数とその応用(単位応答)。")])


# ============================================================
# 3+. 周波数応答と安定判別
# ============================================================
SYSTEMS = {
    "1次遅れ  K/(Ts+1)": "lag",
    "2次系  ωₙ²/(s²+2ζωₙs+ωₙ²)": "second",
    "積分と1次遅れ2つ  K/(s(s+1)(s+2))": "loop",
}


def freq_resp(kind, K, T, z, wn, w):
    s = 1j * w
    if kind == "lag":
        return K / (T * s + 1)
    if kind == "second":
        return wn ** 2 / (s ** 2 + 2 * z * wn * s + wn ** 2)
    return K / (s * (s + 1) * (s + 2))


def phase_deg(kind, T, z, wn, w):
    """位相 [°](連続になるように式で計算する)"""
    w = np.asarray(w, float)
    if kind == "lag":
        return -np.degrees(np.arctan(w * T))
    if kind == "second":
        return -np.degrees(np.arctan2(2 * z * wn * w, wn ** 2 - w ** 2))
    return -90 - np.degrees(np.arctan(w)) - np.degrees(np.arctan(w / 2))


def gain_crossover(K):
    """|K/(iω(iω+1)(iω+2))| = 1 となる ω(ω²(ω²+1)(ω²+4) = K² を二分法で解く)"""
    lo, hi = 1e-6, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        u = mid * mid
        if u * (u + 1) * (u + 4) > K * K:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def tab_freq_stability():
    st.info("安定な系に正弦波を入れると, 十分時間がたった後の出力は**同じ角周波数の正弦波**になり, "
            "振幅と位相のずれは $G(i\\omega)$ で決まる(**周波数応答**)。後半では, 系が安定かどうかを"
            "方程式を解かずに判定する方法(**ラウス・フルビッツの判定**, **ナイキストの判定**)を学ぶ。")

    # ---------- 1. 周波数応答 ----------
    st.subheader("1. 周波数応答")
    st.markdown("**定理** $G(s)$ の極の実部がすべて負(安定)のとき, 入力 $r(t)=A\\sin\\omega t$ に対する出力は, $t\\to\\infty$ で")
    st.latex(r"y(t)\to |G(i\omega)|\,A\sin\left(\omega t+\angle G(i\omega)\right)")
    st.markdown("になる。$|G(i\\omega)|$ を**ゲイン**, $\\angle G(i\\omega)$ を**位相**という。")
    with st.expander("なぜ成り立つか(部分分数分解)"):
        st.markdown("$R(s)=\\dfrac{A\\omega}{s^2+\\omega^2}$ なので, $Y(s)=G(s)\\dfrac{A\\omega}{(s-i\\omega)(s+i\\omega)}$ を部分分数に分ける。")
        st.latex(r"Y(s)=\frac{c}{s-i\omega}+\frac{\bar c}{s+i\omega}+(\text{G の極による項}),\qquad c=\frac{A\,G(i\omega)}{2i}")
        st.markdown("$G$ の極による項は, 極の実部が負なので $t\\to\\infty$ で $0$ になる。残りは")
        st.latex(r"ce^{i\omega t}+\bar ce^{-i\omega t}=2\,\mathrm{Re}\left(ce^{i\omega t}\right)=A|G(i\omega)|\sin\left(\omega t+\angle G(i\omega)\right)")
        st.caption("$G$ に右半平面の極があると, その項が増え続けて正弦波にならない。安定性の条件は欠かせない。")
    st.markdown("安定な系では, $G(i\\omega)$ はインパルス応答 $g(t)$ のフーリエ変換でもある($g(t)=0\\ (t<0)$ なので, $s=i\\omega$ と置くとフーリエ変換の定義と同じ)。")

    st.markdown("**表し方**")
    st.markdown("- **ベクトル軌跡**:$\\omega$ を $0$ から $\\infty$ まで動かしたときの $G(i\\omega)$ を複素平面に描く。\n"
                "- **ボード線図**:横軸を $\\omega$ の対数目盛($0.01,\\ 0.1,\\ 1,\\ 10,\\ \\dots$ が等間隔)にとり, ゲインをデシベル $20\\log_{10}|G(i\\omega)|\\ [\\mathrm{dB}]$ で, 位相を度で描く。"
                "直列結合 $G_1G_2$ では, ゲイン(dB)も位相も**足し算**になる。")

    c = st.columns(5)
    sysname = c[0].radio("伝達関数", list(SYSTEMS), key="cf_sys")
    kind = SYSTEMS[sysname]
    K, T, z, wn = 1.0, 1.0, 0.3, 1.0          # 選んだ伝達関数で使うものだけスライダーを出す
    if kind in ("lag", "loop"):
        K = c[1].slider("K", 0.5, 10.0, 1.0 if kind == "lag" else 2.0, 0.5, key=f"cf_K_{kind}")
    if kind == "lag":
        T = c[2].slider("T", 0.2, 3.0, 1.0, 0.1, key="cf_T")
    if kind == "second":
        z = c[1].slider("ζ", 0.05, 1.5, 0.3, 0.05, key="cf_z")
        wn = c[2].slider("ωₙ", 0.5, 4.0, 1.0, 0.5, key="cf_wn")
    lw = st.slider("入力の角周波数 log₁₀ω", -1.5, 1.5, 0.0, 0.05, key="cf_lw")
    w0 = 10 ** lw
    if kind == "lag":
        st.latex(rf"G(s)=\frac{{K}}{{Ts+1}},\quad |G(i\omega)|=\frac{{K}}{{\sqrt{{1+\omega^2T^2}}}},\quad \angle G(i\omega)=-\tan^{{-1}}\omega T")
    elif kind == "second":
        st.latex(r"G(s)=\frac{\omega_n^2}{s^2+2\zeta\omega_ns+\omega_n^2},\quad G(i\omega)=\frac{\omega_n^2}{\omega_n^2-\omega^2+2i\zeta\omega_n\omega}")
    else:
        st.latex(r"G(s)=\frac{K}{s(s+1)(s+2)}\quad(\text{積分要素があるので, }\omega\to0\text{ でゲインは }\infty)")

    G0 = freq_resp(kind, K, T, z, wn, w0)
    gain, ph = abs(G0), float(phase_deg(kind, T, z, wn, w0))
    m = st.columns(3)
    m[0].metric(r"ゲイン $|G(i\omega)|$", f"{gain:.3f}")
    m[1].metric("ゲイン [dB]", f"{20 * np.log10(gain):.2f}")
    m[2].metric(r"位相 $\angle G(i\omega)$ [°]", f"{ph:.1f}")

    w = np.logspace(-2, 2, 801)
    Gw = freq_resp(kind, K, T, z, wn, w)
    phase = phase_deg(kind, T, z, wn, w)

    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        if kind == "loop":
            sel = w >= 0.3
            fig.add_trace(go.Scatter(x=Gw.real[sel], y=Gw.imag[sel], mode="lines", line=dict(color=C1, width=2.5), name="G(iω)(ω ≥ 0.3)"))
            fig.add_trace(go.Scatter(x=[-1], y=[0], mode="markers", marker=dict(color="red", size=11, symbol="x"), name="点 −1"))
        else:
            fig.add_trace(go.Scatter(x=Gw.real, y=Gw.imag, mode="lines", line=dict(color=C1, width=2.5), name="G(iω)"))
        if kind != "loop" or w0 >= 0.3:
            fig.add_trace(go.Scatter(x=[0, G0.real], y=[0, G0.imag], mode="lines+markers", line=dict(color=C2, width=2),
                                     marker=dict(size=[0, 10]), name=f"ω = {w0:.3g}"))
        layout(fig, title="ベクトル軌跡", xlab="Re", ylab="Im", height=380, equal=True)
        if kind == "loop":
            fig.update_xaxes(range=[-max(2.0, K / 3), 0.5])
            fig.update_yaxes(range=[-max(2.0, K / 3), 0.5])
        show(fig)
    with c2:
        fg = go.Figure()
        fg.add_trace(go.Scatter(x=w, y=20 * np.log10(np.abs(Gw)), mode="lines", line=dict(color=C1, width=2.5), name="ゲイン [dB]"))
        fg.add_trace(go.Scatter(x=[w0], y=[20 * np.log10(gain)], mode="markers", marker=dict(color=C2, size=10), name=f"ω = {w0:.3g}"))
        if kind == "lag":
            asym = np.where(w < 1 / T, 20 * np.log10(K), 20 * np.log10(K) - 20 * np.log10(w * T))
            fg.add_trace(go.Scatter(x=w, y=asym, mode="lines", line=dict(color=GRAY, dash="dash"), name="漸近線"))
        fg.update_xaxes(type="log")
        layout(fg, title="ボード線図(ゲイン)", xlab="ω", ylab="dB", height=280)
        show(fg)
        fp = go.Figure()
        fp.add_trace(go.Scatter(x=w, y=phase, mode="lines", line=dict(color=C3, width=2.5), name="位相 [°]"))
        fp.add_trace(go.Scatter(x=[w0], y=[ph], mode="markers", marker=dict(color=C2, size=10), name=f"ω = {w0:.3g}"))
        if kind != "lag":
            fp.add_hline(y=-180, line=dict(color=GRAY, dash="dash"), annotation_text="−180°",
                         annotation_position="bottom right")
        fp.update_xaxes(type="log")
        layout(fp, title="ボード線図(位相)", xlab="ω", ylab="位相 [°]", height=280)
        show(fp)

    if kind != "loop":
        t = np.linspace(0, 6 * 2 * np.pi / w0, 1500)
        num, den = ([K], [T, 1]) if kind == "lag" else ([wn ** 2], [1, 2 * z * wn, wn ** 2])
        _, y, _ = signal.lsim(signal.lti(num, den), U=np.sin(w0 * t), T=t)
        ft = go.Figure()
        ft.add_trace(go.Scatter(x=t, y=np.sin(w0 * t), mode="lines", line=dict(color=GRAY, dash="dash"), name="入力 sin ωt"))
        ft.add_trace(go.Scatter(x=t, y=y, mode="lines", line=dict(color=C2, width=2.5), name="出力 y(t)"))
        ft.add_trace(go.Scatter(x=t, y=gain * np.sin(w0 * t + np.radians(ph)), mode="lines", line=dict(color=C1, dash="dot"),
                                name="|G| sin(ωt + ∠G)"))
        layout(ft, title="入力と出力(はじめのずれが消えると, 点線と重なる)", xlab="t", height=300)
        show(ft)
    if kind == "loop":
        st.caption("この $G(s)$ は原点に極(積分要素)をもつので, 上の定理の仮定(極の実部がすべて負)をみたさない。"
                   "正弦波を入れても出力は正弦波だけにはならない(一定の値のずれが残る)ので, 入出力のグラフは描いていない。"
                   "ここでの $G(i\\omega)$ は, 後の「4. ナイキストの判定」で閉ループの安定性を調べるために使う。"
                   + ("ベクトル軌跡は $\\omega\\ge0.3$ の部分だけを描いている($\\omega$ が小さいと図の外に出る)。" if w0 < 0.3 else ""))
    if kind == "lag":
        st.caption("1次遅れ系のベクトル軌跡は, 中心 $\\left(\\frac K2,0\\right)$, 半径 $\\frac K2$ の円の下半分になる"
                   "($G=X+iY$ とおくと $X^2+Y^2=KX$)。折点角周波数 $\\omega=\\frac1T$ で, ゲインは最大値の $\\frac{1}{\\sqrt2}$ 倍($-3\\ \\mathrm{dB}$), "
                   "位相は $-45^\\circ$。$\\omega\\gg\\frac1T$ ではゲインが $10$ 倍の $\\omega$ ごとに $20\\ \\mathrm{dB}$ 下がる($-20\\ \\mathrm{dB/dec}$)。")
    elif kind == "second":
        st.caption("$\\zeta<\\frac{1}{\\sqrt2}$ のとき, $\\omega_r=\\omega_n\\sqrt{1-2\\zeta^2}$ でゲインが最大になる(**共振**)。"
                   "$\\omega=\\omega_n$ で位相は $-90^\\circ$, $\\omega\\to\\infty$ で $-180^\\circ$。")

    # ---------- 2. 安定判別 ----------
    st.subheader("2. 安定とは")
    st.markdown("有界な入力に対して出力が必ず有界になる系を**安定**という。$G(s)$ が既約な有理関数(分子と分母に共通因数がなく, 分子の次数 ≦ 分母の次数)のとき, ")
    st.latex(r"\text{安定}\iff G(s)\text{ の極(分母}=0\text{ の根)の実部がすべて負}")
    st.markdown("である。極 $p$ はインパルス応答に $e^{pt}$ の形で現れ, $\\mathrm{Re}\\,p<0$ なら減衰し, $\\mathrm{Re}\\,p>0$ なら増え続け, "
                "$\\mathrm{Re}\\,p=0$ なら減衰しないからである。分母の多項式を**特性多項式**, 分母 $=0$ を**特性方程式**という。")
    st.markdown("**必要条件** 特性多項式 $a_0s^n+a_1s^{n-1}+\\dots+a_n$($a_0>0$)の係数が**すべて正**であること。"
                "根の実部がすべて負なら, 因数 $(s+\\alpha)$, $(s^2+\\beta s+\\gamma)$($\\alpha,\\beta,\\gamma>0$)の積なので, 展開した係数は正になる。")
    st.markdown("ただし逆は成り立たない。例:$s^3+s^2+s+2=0$ は係数がすべて正だが, 実部が正の根をもつ(下の判定で確かめられる)。")

    st.subheader("3. ラウス・フルビッツの安定判別法")
    st.markdown("**ラウス表** 1行目に $a_0,a_2,a_4,\\dots$, 2行目に $a_1,a_3,a_5,\\dots$ を並べ, 3行目からは, すぐ上の2行から")
    st.latex(r"b_k=\frac{a_1a_{2k}-a_0a_{2k+1}}{a_1}\quad(\text{たすき掛けを }a_1\text{ で割る})")
    st.markdown("のように作る。**左端の列(ラウス数列)がすべて正なら安定**で, 符号が変わる回数が, 実部が正の根の個数に等しい"
                "(左端の列に $0$ が現れないとき。$0$ が現れる場合は虚軸上や原点に対称な根があり, 別の扱いが必要になる)。")
    st.markdown("**フルビッツの判定**(同じ内容を行列式で書いたもの)2次・3次では次のようになる。")
    st.latex(r"s^2+a_1s+a_2:\quad a_1>0,\ a_2>0")
    st.latex(r"s^3+a_1s^2+a_2s+a_3:\quad a_1>0,\ a_3>0,\ a_1a_2>a_3")
    with st.expander("3次の条件の導き方(ラウス表)"):
        st.latex(r"\begin{array}{c|cc} s^3 & 1 & a_2\\ s^2 & a_1 & a_3\\ s^1 & \dfrac{a_1a_2-a_3}{a_1} & 0\\ s^0 & a_3 & \end{array}")
        st.markdown("左端の列 $1,\\ a_1,\\ \\dfrac{a_1a_2-a_3}{a_1},\\ a_3$ がすべて正であることが条件で, "
                    "$a_1>0,\\ a_3>0,\\ a_1a_2>a_3$ になる。")

    st.markdown("**動かして確かめる** 制御対象 $G(s)=\\dfrac{1}{s(s+1)(s+2)}$ を比例ゲイン $K$ で単位フィードバック制御すると, 特性方程式は")
    st.latex(r"s(s+1)(s+2)+K=s^3+3s^2+2s+K=0")
    st.markdown("3次の条件より, 安定なのは $3\\cdot2>K>0$, つまり $0<K<6$ のときである。")
    Kc = st.slider("比例ゲイン K", 0.5, 10.0, 3.0, 0.5, key="cf_Kc")
    coef = [1.0, 3.0, 2.0, Kc]
    roots = np.roots(coef)
    rt = routh_table(coef)
    first = [r[0] for r in rt]
    changes = sum(1 for a, b in zip(first, first[1:]) if a * b < 0)
    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        fig.add_vline(x=0, line=dict(color=GRAY))
        fig.add_hline(y=0, line=dict(color=GRAY))
        fig.add_vrect(x0=-4, x1=0, fillcolor="rgba(44,160,44,0.08)", line_width=0)
        fig.add_trace(go.Scatter(x=roots.real, y=roots.imag, mode="markers",
                                 marker=dict(size=12, color=[C2 if r.real > 1e-9 else C1 for r in roots], symbol="x"),
                                 name="閉ループの極"))
        layout(fig, title="特性方程式の根(緑は左半平面)", xlab="Re", ylab="Im", height=340, xrange=(-4, 1.5), yrange=(-3, 3))
        show(fig)
    with c2:
        body = r"\\ ".join(rf"s^{3 - i} & {r[0]:.3g} & " + (f"{r[1]:.3g}" if i < 3 else "") for i, r in enumerate(rt))
        st.markdown("**ラウス表**")
        st.latex(r"\begin{array}{c|cc}" + body + r"\end{array}")
        st.markdown("左端の列:" + ", ".join(f"${v:.3g}$" for v in first))
        if changes == 0 and Kc < 6:
            st.success(f"符号の変化 $0$ 回:安定($K={Kc:g}<6$)。")
        elif abs(Kc - 6) < 1e-9:
            st.warning("$K=6$:安定限界。$s^1$ の行が $0$ になり, 極 $\\pm i\\sqrt2$ が虚軸上にある(一定の振幅で振動し続ける)。")
        else:
            st.error(f"符号の変化 ${changes}$ 回:実部が正の根が ${changes}$ 個あり, 不安定。")
    t = np.linspace(0, 20, 2001)
    y = step_resp([Kc], coef, t)
    fig = go.Figure(go.Scatter(x=t, y=np.clip(y, -5, 5), mode="lines", line=dict(color=C2, width=2.5), name="ステップ応答"))
    fig.add_hline(y=1, line=dict(color=GRAY, dash="dash"))
    layout(fig, title="閉ループのステップ応答(±5 で切って表示)", xlab="t", height=300)
    show(fig)

    # ---------- 4. ナイキストの判定(簡易) ----------
    st.subheader("4. ナイキストの安定判別法(簡易判定)")
    st.markdown("閉ループの特性方程式は $1+G(s)=0$ である。開ループ $G(s)$ のベクトル軌跡と点 $-1$ の位置関係から, 閉ループの安定性がわかる。")
    st.markdown("**簡易判定** 開ループ伝達関数 $G(s)$ が右半平面に極をもたない(原点の極はあってよい)とき, "
                "$\\omega$ を $0$ から $\\infty$ へ動かしたベクトル軌跡が, **点 $-1$ を左側に見て進めば**閉ループは安定, "
                "右側に見て進めば不安定である。")
    st.caption("理由は, $1+G(s)$ の右半平面の零点の個数を, 偏角の原理(④ 複素関数の留数の応用)で数えることにある。ここでは簡易判定だけを扱う。")
    Kn = st.slider("K(開ループ G(s) = K/(s(s+1)(s+2)))", 0.5, 12.0, 3.0, 0.5, key="cf_Kn")
    wq = np.logspace(-0.6, 1.5, 600)
    Gq = Kn / (1j * wq * (1j * wq + 1) * (1j * wq + 2))
    wpc = np.sqrt(2)                       # 位相交差角周波数(∠G = −180°)
    gm = 6 / Kn                            # |G(i√2)| = K/6
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=Gq.real, y=Gq.imag, mode="lines", line=dict(color=C1, width=2.5), name="G(iω)(ω が増える向きへ)"))
    fig.add_trace(go.Scatter(x=[-1], y=[0], mode="markers", marker=dict(color="red", size=12, symbol="x"), name="点 −1"))
    fig.add_trace(go.Scatter(x=[-Kn / 6], y=[0], mode="markers", marker=dict(color=C2, size=10), name="実軸との交点 −K/6(ω = √2)"))
    th = np.linspace(0, 2 * np.pi, 200)
    fig.add_trace(go.Scatter(x=np.cos(th), y=np.sin(th), mode="lines", line=dict(color=GRAY, dash="dot"), name="単位円"))
    k = len(wq) // 3
    fig.add_annotation(x=Gq.real[k + 5], y=Gq.imag[k + 5], ax=Gq.real[k], ay=Gq.imag[k], xref="x", yref="y", axref="x", ayref="y",
                       showarrow=True, arrowhead=3, arrowsize=1.5, arrowcolor=C1, text="")
    R = max(2.2, Kn / 6 + 0.6)
    layout(fig, title="開ループのベクトル軌跡と点 −1", xlab="Re", ylab="Im", height=420, equal=True, xrange=(-R, 0.6), yrange=(-R, 0.6))
    show(fig)
    st.latex(r"G(i\omega)=\frac{K}{i\omega(i\omega+1)(i\omega+2)}=\frac{K}{-3\omega^2+i\omega(2-\omega^2)}")
    st.markdown("虚部 $=0$ になるのは $\\omega=\\sqrt2$ のときで, そこで $G(i\\sqrt2)=-\\dfrac K6$。"
                "この点が $-1$ より右($K<6$)なら安定で, ラウス・フルビッツの結果と一致する。")
    m = st.columns(2)
    m[0].metric(r"ゲイン余裕 $20\log_{10}\dfrac{6}{K}$ [dB]", f"{20 * np.log10(gm):.2f}")
    # 位相余裕:|G| = 1 となる ω で 180° + ∠G
    wgc = gain_crossover(Kn)
    pm = 180 + float(phase_deg("loop", 1, 0, 1, wgc))
    m[1].metric("位相余裕 [°]", f"{pm:.1f}", help=f"|G(iω)| = 1 となる ω ≈ {wgc:.3f}")
    st.caption("**ゲイン余裕**:位相が $-180^\\circ$ になる角周波数で, ゲインをあと何倍(何 dB)上げると不安定になるか。"
               "**位相余裕**:ゲインが $1$($0\\ \\mathrm{dB}$)になる角周波数で, 位相があと何度遅れると不安定になるか。"
               "どちらも正なら安定で, 大きいほど安定性に余裕がある。")

    # ---------- 5. 歴史 ----------
    with st.expander("歴史"):
        st.markdown("- 1868年, マクスウェル(J. C. Maxwell)が蒸気機関の調速機(ガバナー)の安定性を論じ, 特性方程式の根の問題として定式化した。\n"
                    "- 1877年, ラウス(E. J. Routh)が, この問題を扱った論文でケンブリッジ大学のアダムズ賞を受けた(ラウス表)。\n"
                    "- 1895年, フルビッツ(A. Hurwitz)が, 同僚の技術者ストドラ(A. Stodola)にたずねられて, ラウスとは独立に行列式による条件を導いた。\n"
                    "- 1932年, ナイキスト(H. Nyquist)がベル研究所で, 帰還増幅器の安定性をベクトル軌跡で判定する方法を発表した。")

    # ---------- 練習問題 ----------
    with st.expander("練習問題"):
        st.markdown("**問1** $G(s)=\\dfrac{4}{2s+1}$ の, 角周波数 $\\omega=\\dfrac12$ でのゲインと位相を求めよ。")
        st.markdown("**問2** 特性方程式 $s^3+4s^2+3s+K=0$ の系が安定になる $K$ の範囲を求めよ。")
        st.markdown("**問3** $s^3+s^2+s+2=0$ のラウス表を作り, 実部が正の根の個数を求めよ。")
        st.markdown("**問4** 開ループ伝達関数 $G(s)=\\dfrac{2}{s(s+1)(s+2)}$ のゲイン余裕を求めよ(倍率と dB)。")
        if st.toggle("解答・解説を表示", key="pr_ctl_freq"):
            st.markdown("**答1** $\\omega T=\\dfrac12\\cdot2=1$ なので")
            st.latex(r"|G|=\frac{4}{\sqrt{1+1}}=2\sqrt2,\qquad \angle G=-\tan^{-1}1=-45^\circ")
            st.markdown("**答2** $a_1=4,\\ a_2=3,\\ a_3=K$ で, $a_3>0$ と $a_1a_2>a_3$ より")
            st.latex(r"0<K<12")
            st.markdown("**答3**")
            st.latex(r"\begin{array}{c|cc} s^3 & 1 & 1\\ s^2 & 1 & 2\\ s^1 & \dfrac{1\cdot1-1\cdot2}{1}=-1 & 0\\ s^0 & 2 & \end{array}")
            st.markdown("左端の列 $1,1,-1,2$ は符号が $2$ 回変わるので, 実部が正の根は $2$ 個(不安定)。")
            st.markdown("**答4** 位相が $-180^\\circ$ になるのは $\\omega=\\sqrt2$ で, $|G(i\\sqrt2)|=\\dfrac26=\\dfrac13$。")
            st.latex(r"\text{ゲイン余裕}=3\ \text{倍}=20\log_{10}3\approx9.5\ \mathrm{dB}")

    from topics.fourier_kernels import page_refs
    page_refs([("oshita1983", "第5章 §2:周波数応答(ベクトル軌跡, ボード線図), §3:安定判別(Routh・Hurwitz・Nyquist)。"),
               ("routh1877", "ラウスの安定判別(アダムズ賞の論文)。"),
               ("hurwitz1895", "フルビッツの安定判別(行列式による条件)。"),
               ("nyquist1932", "ナイキストの安定判別(帰還増幅器の安定性)。")])
