"""⑥ その他:デルタ関数のモデル関数/フーリエ変換とフーリエ級数の関係
(サンプリング定理は ③ フーリエ解析 第3章 5節(topics/dft.py)へ移した)"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from common import C1, C2, GRAY, layout, show

PI = np.pi

DELTA = {
    "矩形": dict(d=lambda t, e: (np.abs(t) < e / 2) / e,
                F=lambda w, e: np.where(np.abs(w) < 1e-12, 1.0, np.sin(w * e / 2) / np.where(w == 0, 1, w * e / 2)),
                tex=r"\delta_\varepsilon(t)=\begin{cases}\frac1\varepsilon&(|t|<\frac\varepsilon2)\\0&(\text{その他})\end{cases}",
                Ftex=r"\frac{\sin(\omega\varepsilon/2)}{\omega\varepsilon/2}"),
    "ガウス": dict(d=lambda t, e: np.exp(-t ** 2 / (2 * e * e)) / (e * np.sqrt(2 * PI)),
                F=lambda w, e: np.exp(-(e * w) ** 2 / 2),
                tex=r"\delta_\varepsilon(t)=\frac{1}{\varepsilon\sqrt{2\pi}}e^{-t^2/(2\varepsilon^2)}",
                Ftex=r"e^{-\varepsilon^2\omega^2/2}"),
    "ローレンツ(コーシー)": dict(d=lambda t, e: e / (PI * (t * t + e * e)),
                          F=lambda w, e: np.exp(-e * np.abs(w)),
                          tex=r"\delta_\varepsilon(t)=\frac{1}{\pi}\frac{\varepsilon}{t^2+\varepsilon^2}",
                          Ftex=r"e^{-\varepsilon|\omega|}"),
    "sinc(ディリクレ核型)": dict(d=lambda t, e: np.where(np.abs(t) < 1e-12, 1 / (PI * e),
                                                    np.sin(t / e) / (PI * np.where(t == 0, 1, t))),
                             F=lambda w, e: (np.abs(w) < 1 / e).astype(float),
                             tex=r"\delta_\varepsilon(t)=\frac{\sin(t/\varepsilon)}{\pi t}",
                             Ftex=r"\begin{cases}1&(|\omega|<1/\varepsilon)\\0&(|\omega|>1/\varepsilon)\end{cases}"),
}
TESTF = {
    "g(t) = cos t": (np.cos, 1.0),
    "g(t) = e^{−(t−0.5)²}": (lambda t: np.exp(-(t - 0.5) ** 2), np.exp(-0.25)),
    "g(t) = 1/(1 + t²) + sin t": (lambda t: 1 / (1 + t ** 2) + np.sin(t), 1.0),
}


# ============================================================
def tab_series_vs_transform():
    st.info("周期 $T$ のパルス列のフーリエ係数は, 1個のパルスのフーリエ変換の値を飛び飛びに拾ったもの。"
            "$T\\to\\infty$(周期がなくなる)で, 線スペクトルの間隔が詰まり, 級数が積分(フーリエ変換)になる。")
    st.latex(r"c_n=\frac1T\int_{-T/2}^{T/2}f(t)e^{-in\omega_0t}dt=\frac1TF(n\omega_0),\quad \omega_0=\frac{2\pi}{T}")
    st.latex(r"f(t)=\sum_n c_ne^{in\omega_0t}=\frac{1}{2\pi}\sum_nF(n\omega_0)e^{in\omega_0t}\,\omega_0\ "
             r"\xrightarrow{T\to\infty}\ \frac{1}{2\pi}\int_{-\infty}^{\infty}F(\omega)e^{i\omega t}d\omega")
    st.caption("ここで $f$ は1個のパルス($|t|\\ge\\dfrac T2$ で $0$)で, パルス列はそれを周期 $T$ でくり返したもの。"
               "$c_n=\\dfrac1TF(n\\omega_0)$ はこの条件のもとで成り立つ。最後の極限は, 和を積分の近似(区分求積)とみた形式的な計算である"
               "(きちんとした証明は ③ フーリエ解析のフーリエの積分定理)。")
    T = st.slider("周期 T", 1.5, 30.0, 4.0, 0.5, key="sv_T")
    w0 = 2 * PI / T
    F = lambda w: np.where(np.abs(w) < 1e-12, 1.0, 2 * np.sin(w / 2) / np.where(w == 0, 1, w))  # noqa: E731
    t = np.linspace(-15, 15, 3001)
    train = (np.abs(((t + T / 2) % T) - T / 2) < 0.5).astype(float)
    fig = go.Figure(go.Scatter(x=t, y=train, mode="lines", line=dict(color=C1), name="パルス列(幅 1)"))
    layout(fig, title=f"周期 T = {T:g} のパルス列", xlab="t", height=240, legend=False, yrange=(-0.2, 1.3))
    show(fig)
    nmax = int(30 / w0)
    n = np.arange(-nmax, nmax + 1)
    wn = n * w0
    w = np.linspace(-30, 30, 2001)
    fig = go.Figure(go.Scatter(x=w, y=F(w), mode="lines", line=dict(color=GRAY, dash="dot"), name="F(ω)(1個のパルス)"))
    xs, ys = [], []
    for x_, y_ in zip(wn, T * (F(wn) / T)):
        xs += [x_, x_, None]
        ys += [0, y_, None]
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=C2, width=2), name="T·c_n(線スペクトル)"))
    fig.add_trace(go.Scatter(x=wn, y=F(wn), mode="markers", marker=dict(color=C2, size=5), showlegend=False))
    layout(fig, title=f"線スペクトルの間隔 ω₀ = 2π/T = {w0:.3f}", xlab="ω", height=360)
    show(fig)
    st.caption("$T$ を大きくすると, 線(赤)が $F(\\omega)=\\dfrac{2\\sin(\\omega/2)}{\\omega}$(灰色, 幅 $1$ のパルス)の上にびっしり並んでいく。")
