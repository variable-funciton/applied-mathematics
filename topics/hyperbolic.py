"""② ラプラス変換 第1章 1+. 双曲線関数(準備):sinh, cosh, tanh の定義と基本の性質

note() は, 双曲線関数を使うほかのページに置く「定義の確認」(折りたたみ)。
"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from common import C1, C2, C3, GRAY, layout, show

DEF = (r"\sinh x=\frac{e^x-e^{-x}}{2},\qquad \cosh x=\frac{e^x+e^{-x}}{2},\qquad "
       r"\tanh x=\frac{\sinh x}{\cosh x}=\frac{e^x-e^{-x}}{e^x+e^{-x}}")


def note(complex_=False):
    """双曲線関数の定義の確認。complex_=True なら三角関数との関係も示す"""
    with st.expander("双曲線関数 $\\sinh$, $\\cosh$, $\\tanh$ の定義"):
        st.latex(DEF)
        st.latex(r"\cosh^2x-\sinh^2x=1,\qquad (\sinh x)'=\cosh x,\qquad (\cosh x)'=\sinh x")
        if complex_:
            st.markdown("$x$ が複素数でも同じ式で定義する。オイラーの公式から, 実数 $y$ について")
            st.latex(r"\cos(iy)=\cosh y,\quad \sin(iy)=i\sinh y,\qquad \cosh(iy)=\cos y,\quad \sinh(iy)=i\sin y")
        st.caption("くわしくは「② ラプラス変換」第1章の「1+. 双曲線関数(準備)」を参照。")


def tab_hyperbolic():
    st.info("$\\sinh$, $\\cosh$, $\\tanh$ は, 指数関数 $e^x$ と $e^{-x}$ を組み合わせた関数で, **双曲線関数**という。"
            "$y^{\\prime\\prime}=\\omega^2y$ の解や熱・振動の問題によく出てくる。初めて見る人は, ここで定義を確認しておこう。")

    st.subheader("1. 定義")
    st.latex(r"\boxed{\ " + DEF + r"\ }")
    st.markdown("| 記号 | 読み方 | 定義域 | 値域 |\n|---|---|---|---|\n"
                "| $\\sinh x$ | ハイパボリックサイン | すべての実数 | すべての実数 |\n"
                "| $\\cosh x$ | ハイパボリックコサイン | すべての実数 | $\\cosh x\\ge1$ |\n"
                "| $\\tanh x$ | ハイパボリックタンジェント | すべての実数 | $-1<\\tanh x<1$ |")
    st.markdown("$\\cosh x$ は $e^x$ と $e^{-x}$ の平均である。$x$ を動かして, 値を確かめよう。")
    x0 = st.slider("x", -3.0, 3.0, 1.0, 0.1, key="hy_x")
    x = np.linspace(-3, 3, 301)
    cA, cB = st.columns(2)
    with cA:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x, y=np.exp(x) / 2, mode="lines", line=dict(color=GRAY, dash="dot"), name="e^x / 2"))
        fig.add_trace(go.Scatter(x=x, y=np.exp(-x) / 2, mode="lines", line=dict(color=GRAY, dash="dash"), name="e^{−x} / 2"))
        fig.add_trace(go.Scatter(x=x, y=np.cosh(x), mode="lines", line=dict(color=C2, width=3), name="cosh x(和)"))
        fig.add_trace(go.Scatter(x=x, y=np.sinh(x), mode="lines", line=dict(color=C1, width=3), name="sinh x(差)"))
        fig.add_trace(go.Scatter(x=[x0, x0], y=[np.cosh(x0), np.sinh(x0)], mode="markers", marker=dict(color=[C2, C1], size=10), showlegend=False))
        layout(fig, xlab="x", height=380, yrange=(-6, 6))
        show(fig)
    with cB:
        fig = go.Figure(go.Scatter(x=x, y=np.tanh(x), mode="lines", line=dict(color=C3, width=3), name="tanh x"))
        fig.add_trace(go.Scatter(x=[x0], y=[np.tanh(x0)], mode="markers", marker=dict(color=C3, size=10), showlegend=False))
        for v in (1, -1):
            fig.add_hline(y=v, line=dict(color=GRAY, dash="dot"))
        layout(fig, xlab="x", height=380, yrange=(-1.3, 1.3))
        show(fig)
    st.latex(rf"x={x0:g}:\quad \sinh x\approx{np.sinh(x0):.4f},\quad \cosh x\approx{np.cosh(x0):.4f},\quad \tanh x\approx{np.tanh(x0):.4f},"
             rf"\quad \cosh^2x-\sinh^2x={np.cosh(x0) ** 2 - np.sinh(x0) ** 2:.4f}")
    st.caption("$x$ が大きいとき $e^{-x}$ はほとんど $0$ なので, $\\sinh x\\approx\\cosh x\\approx\\dfrac{e^x}{2}$, $\\tanh x\\approx1$ になる。")

    st.subheader("2. 三角関数と似ているところ・違うところ")
    st.markdown("| | 三角関数 | 双曲線関数 |\n|---|---|---|\n"
                "| 基本の関係 | $\\cos^2x+\\sin^2x=1$ | $\\cosh^2x\\mathbf{-}\\sinh^2x=1$ |\n"
                "| 偶関数・奇関数 | $\\cos$ は偶, $\\sin$ は奇 | $\\cosh$ は偶, $\\sinh$ は奇 |\n"
                "| $0$ での値 | $\\cos0=1$, $\\sin0=0$ | $\\cosh0=1$, $\\sinh0=0$ |\n"
                "| 微分 | $(\\sin x)^{\\prime}=\\cos x$, $(\\cos x)^{\\prime}=-\\sin x$ | $(\\sinh x)^{\\prime}=\\cosh x$, $(\\cosh x)^{\\prime}=\\sinh x$ |\n"
                "| $\\tan$, $\\tanh$ の微分 | $\\dfrac{1}{\\cos^2x}$ | $\\dfrac{1}{\\cosh^2x}$ |\n"
                "| 加法定理 | $\\sin(x+y)=\\sin x\\cos y+\\cos x\\sin y$ | $\\sinh(x+y)=\\sinh x\\cosh y+\\cosh x\\sinh y$ |\n"
                "| | $\\cos(x+y)=\\cos x\\cos y-\\sin x\\sin y$ | $\\cosh(x+y)=\\cosh x\\cosh y+\\sinh x\\sinh y$ |\n"
                "| 周期 | $2\\pi$ | なし(実数の範囲) |")
    st.markdown("どれも定義の式から直接確かめられる。たとえば")
    st.latex(r"\cosh^2x-\sinh^2x=\frac{(e^{2x}+2+e^{-2x})-(e^{2x}-2+e^{-2x})}{4}=1,\qquad "
             r"(\cosh x)'=\frac{e^x-e^{-x}}{2}=\sinh x")
    st.caption("$X=\\cosh t$, $Y=\\sinh t$ とおくと $X^2-Y^2=1$ なので, 点 $(X,Y)$ は**双曲線**の右側の枝を動く。これが名前の由来である。"
               "また $\\sinh^2x$ は $(\\sinh x)^2$ の意味で, $\\sinh^{-1}x$ は逆関数を表す($\\dfrac{1}{\\sinh x}$ ではない)。")
    st.markdown("**オイラーの公式とのつながり**  $e^{i\\theta}=\\cos\\theta+i\\sin\\theta$ から $\\cos\\theta=\\dfrac{e^{i\\theta}+e^{-i\\theta}}{2}$, "
                "$\\sin\\theta=\\dfrac{e^{i\\theta}-e^{-i\\theta}}{2i}$ となり, 双曲線関数の定義とよく似ている。$\\theta=ix$ とおくと")
    st.latex(r"\cos(ix)=\cosh x,\qquad \sin(ix)=i\sinh x")

    st.subheader("3. 微分方程式の解に現れる")
    st.markdown("$y^{\\prime\\prime}=-\\omega^2y$ の解は $\\cos\\omega x$ と $\\sin\\omega x$ の組み合わせだった。符号を変えた $y^{\\prime\\prime}=\\omega^2y$ の解は")
    st.latex(r"y=C_1e^{\omega x}+C_2e^{-\omega x}=A\cosh\omega x+B\sinh\omega x\qquad(A=C_1+C_2,\ B=C_1-C_2)")
    st.markdown("どちらの形でも同じ解を表すが, $\\cosh0=1$, $\\sinh0=0$ なので, $x=0$ での条件があるときは右の形が便利で, "
                "$A=y(0)$, $B=\\dfrac{y^{\\prime}(0)}{\\omega}$ とすぐに決まる。")
    st.markdown("- 機械:冷却フィンの温度分布 $\\dfrac{\\cosh m(L-x)}{\\cosh mL}$, フィン効率 $\\dfrac{\\tanh mL}{mL}$\n"
                "- 都市:両端を持って垂らしたロープの形(懸垂線)$y=a\\cosh\\dfrac xa$\n"
                "- 偏微分方程式:長方形の板の定常温度(ラプラス方程式)に出てくる $\\sinh n\\pi y$")

    st.subheader("4. ラプラス変換")
    st.markdown("$\\mathcal L[e^{at}]=\\dfrac{1}{s-a}$ と線形性だけで求められる。")
    st.latex(r"\mathcal L[\sinh\omega t]=\frac12\left(\frac{1}{s-\omega}-\frac{1}{s+\omega}\right)=\frac{\omega}{s^2-\omega^2},\qquad "
             r"\mathcal L[\cosh\omega t]=\frac12\left(\frac{1}{s-\omega}+\frac{1}{s+\omega}\right)=\frac{s}{s^2-\omega^2}\qquad(s>|\omega|)")
    st.caption("$\\sin\\omega t$, $\\cos\\omega t$ の公式の分母 $s^2+\\omega^2$ が $s^2-\\omega^2$ に変わるだけである。")

    with st.expander("練習問題"):
        st.markdown("**問1** $\\sinh(\\log2)$, $\\cosh(\\log2)$, $\\tanh(\\log2)$ の値を求めよ。")
        st.markdown("**問2** $\\sinh2x=2\\sinh x\\cosh x$ を, 定義の式から示せ。")
        st.markdown("**問3** $y^{\\prime\\prime}=4y$, $y(0)=3$, $y^{\\prime}(0)=2$ を解け。")
        st.markdown("**問4** $\\dfrac{2s+3}{s^2-9}$ の逆ラプラス変換を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_hyperbolic"):
            st.markdown("**答1** $e^{\\log2}=2$, $e^{-\\log2}=\\dfrac12$ なので")
            st.latex(r"\sinh(\log2)=\frac{2-\frac12}{2}=\frac34,\qquad \cosh(\log2)=\frac{2+\frac12}{2}=\frac54,\qquad \tanh(\log2)=\frac35")
            st.markdown("**答2**")
            st.latex(r"2\sinh x\cosh x=2\cdot\frac{e^x-e^{-x}}{2}\cdot\frac{e^x+e^{-x}}{2}=\frac{e^{2x}-e^{-2x}}{2}=\sinh2x")
            st.markdown("**答3** $y=A\\cosh2x+B\\sinh2x$ とおくと $A=y(0)=3$, $2B=y^{\\prime}(0)=2$ より $B=1$。")
            st.latex(r"y=3\cosh2x+\sinh2x\qquad(=2e^{2x}+e^{-2x})")
            st.markdown("**答4**")
            st.latex(r"\frac{2s+3}{s^2-9}=2\cdot\frac{s}{s^2-3^2}+\frac{3}{s^2-3^2}\ \Longrightarrow\ 2\cosh3t+\sinh3t")
