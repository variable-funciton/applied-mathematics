"""④ 複素関数:等角写像・定義域の色付け・留数定理・実積分への応用"""
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from common import C1, C2, C3, C4, GRAY, fmt_c, hsv_to_rgb, layout, show, trapz
from topics import hyperbolic

PI = np.pi

MAPS = {
    "w = z²": dict(f=lambda z: z ** 2, tex=r"w=z^2"),
    "w = 1/z": dict(f=lambda z: 1 / z, tex=r"w=\frac1z"),
    "w = e^z": dict(f=np.exp, tex=r"w=e^z=e^x(\cos y+i\sin y)"),
    "w = z + 1/z(ジューコフスキー変換)": dict(f=lambda z: z + 1 / z, tex=r"w=z+\frac1z"),
    "w = (z − 1)/(z + 1)(メビウス変換)": dict(f=lambda z: (z - 1) / (z + 1), tex=r"w=\frac{z-1}{z+1}"),
    "w = sin z": dict(f=np.sin, tex=r"w=\sin z"),
}




# ---------- 写像 ----------
def _gradient(i, n, base):
    """系列ごとの色(濃→淡)"""
    t = i / max(n - 1, 1)
    if base == "blue":
        return f"rgb({int(30 + 120 * t)},{int(80 + 100 * t)},{int(200 - 40 * t)})"
    return f"rgb({int(214 - 20 * t)},{int(60 + 120 * t)},{int(40 + 20 * t)})"


def tab_mapping():
    st.info("$z$ 平面の格子が, $w=f(z)$ でどう曲がるかを見る。"
            "$f$ が正則で $f'(z)\\ne0$ の点では**格子の直交(角度)が保たれる**(等角写像)。")
    c1, c2 = st.columns(2)
    name = c1.selectbox("写像", list(MAPS), key="cm_map")
    grid = c2.radio("z 平面の図形", ["直交格子", "極座標格子"], horizontal=True, key="cm_grid")
    f = MAPS[name]["f"]
    st.latex(MAPS[name]["tex"])

    lines = []  # (z の配列, 系列, 番号, 本数)
    nl = 9
    s = np.linspace(0, 1, 500)
    if grid == "直交格子":
        d1, d2 = st.columns(2)
        xr = d1.slider("x の範囲", -3.0, 3.0, (0.2, 1.8) if "1/z" in name else (-1.5, 1.5), 0.1,
                       key=f"cm_xr_{name}")
        yr = d2.slider("y の範囲", -3.0, 3.0, (-1.0, 1.0) if "e^z" not in name else (-1.5, 1.5), 0.1,
                       key=f"cm_yr_{name}")
        for i, x in enumerate(np.linspace(*xr, nl)):
            lines.append((x + 1j * (yr[0] + (yr[1] - yr[0]) * s), "A", i, nl))
        for i, y in enumerate(np.linspace(*yr, nl)):
            lines.append((xr[0] + (xr[1] - xr[0]) * s + 1j * y, "B", i, nl))
        labA, labB = "x = 一定", "y = 一定"
    else:
        d1, d2 = st.columns(2)
        rr = d1.slider("r の範囲", 0.1, 3.0, (0.5, 1.5), 0.1, key="cm_rr")
        tr = d2.slider("θ の範囲(度)", 0, 360, (0, 360), 15, key="cm_tr")
        th = np.radians(np.linspace(*tr, 500))
        for i, r in enumerate(np.linspace(*rr, nl)):
            lines.append((r * np.exp(1j * th), "A", i, nl))
        ang = np.radians(np.linspace(tr[0], tr[1], nl if tr[1] - tr[0] < 360 else nl + 1))[:nl]
        for i, a in enumerate(ang):
            lines.append(((rr[0] + (rr[1] - rr[0]) * s) * np.exp(1j * a), "B", i, nl))
        labA, labB = "r = 一定(円)", "θ = 一定(半直線)"

    e1, e2 = st.columns(2)
    x0 = e1.slider("注目する点 z₀ の実部", -2.0, 2.0, 0.6, 0.05, key="cm_x0")
    y0 = e2.slider("注目する点 z₀ の虚部", -2.0, 2.0, 0.6, 0.05, key="cm_y0")
    z0 = np.complex128(x0 + 1j * y0)

    WCLIP = 8.0
    figz, figw = go.Figure(), go.Figure()
    for z, fam, i, n in lines:
        col = _gradient(i, n, "blue" if fam == "A" else "red")
        show_leg = i == 0
        lab = labA if fam == "A" else labB
        figz.add_trace(go.Scatter(x=z.real, y=z.imag, mode="lines", line=dict(color=col, width=2),
                                  name=lab, legendgroup=fam, showlegend=show_leg, hoverinfo="skip"))
        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            w = f(z)
        w = np.where(np.abs(w) > WCLIP, np.nan, w)
        figw.add_trace(go.Scatter(x=w.real, y=w.imag, mode="lines", line=dict(color=col, width=2),
                                  name=lab, legendgroup=fam, showlegend=show_leg, hoverinfo="skip"))

    # 注目点の小さな十字:角度が保たれるか
    h = 0.12
    cross = [(z0 - h + 2 * h * s, C3), (z0 - 1j * h + 2j * h * s, C4)]
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        for zc, col in cross:
            figz.add_trace(go.Scatter(x=zc.real, y=zc.imag, mode="lines", line=dict(color=col, width=4),
                                      showlegend=False))
            wc = f(zc)
            wc = np.where(np.abs(wc) > WCLIP, np.nan, wc)
            figw.add_trace(go.Scatter(x=wc.real, y=wc.imag, mode="lines", line=dict(color=col, width=4),
                                      showlegend=False))
        w0 = f(z0)
        dh = 1e-6
        fp = (f(z0 + dh) - f(z0 - dh)) / (2 * dh)
    figz.add_trace(go.Scatter(x=[x0], y=[y0], mode="markers", marker=dict(color="black", size=8),
                              name="z₀"))
    if np.isfinite(w0) and abs(w0) <= WCLIP:
        figw.add_trace(go.Scatter(x=[np.real(w0)], y=[np.imag(w0)], mode="markers",
                                  marker=dict(color="black", size=8), name="f(z₀)"))

    if "ジューコフスキー" in name and st.checkbox("円を写して翼型をつくる", value=True, key="cm_wing"):
        g1, g2 = st.columns(2)
        a = g1.slider("円の中心のずれ(左へ)", 0.0, 0.3, 0.1, 0.01, key="cm_wa")
        b = g2.slider("円の中心のずれ(上へ)", 0.0, 0.3, 0.1, 0.01, key="cm_wb")
        c = -a + 1j * b
        R = abs(1 - c)
        zc = c + R * np.exp(1j * np.linspace(0, 2 * PI, 600))
        wc = f(zc)
        figz.add_trace(go.Scatter(x=zc.real, y=zc.imag, mode="lines", fill="toself",
                                  fillcolor="rgba(255,127,14,0.25)", line=dict(color=C4, width=3),
                                  name="z = 1 を通る円"))
        figw.add_trace(go.Scatter(x=wc.real, y=wc.imag, mode="lines", fill="toself",
                                  fillcolor="rgba(255,127,14,0.25)", line=dict(color=C4, width=3),
                                  name="翼型"))
        st.caption("$z=1$ を通り, $z=-1$ を内側に含む円は, 尖った後縁をもつ翼の形に写る"
                   "($z=1$ では $f'(z)=1-\\dfrac{1}{z^2}=0$ なので角度が保たれず, 尖る)。")

    layout(figz, title="z 平面", height=480, equal=True, xlab="x = Re z", ylab="y = Im z")
    layout(figw, title="w 平面", height=480, equal=True, xlab="u = Re w", ylab="v = Im w")
    cA, cB = st.columns(2)
    with cA:
        show(figz)
    with cB:
        show(figw)

    if np.isfinite(fp) and np.isfinite(w0):
        st.write(f"$z_0={fmt_c(z0, 2).replace('−', '-')}$ で $f'(z_0)\\approx{fmt_c(fp, 3).replace('−', '-')}$ → 近くの図形は "
                 f"$|f'(z_0)|\\approx{abs(fp):.3f}$ 倍に拡大され, $\\arg f'(z_0)\\approx{np.degrees(np.angle(fp)):.1f}^\\circ$ 回転する"
                 "(緑とオレンジの十字が, 直交したまま写っていることを確かめよう)。")
    if np.isfinite(fp) and abs(fp) < 0.05:
        st.warning("$f'(z_0)\\approx0$ の点(臨界点)の近くでは角度が保たれません。"
                   "例えば $w=z^2$ では原点で角度が $2$ 倍になります。")

    with st.expander("練習問題"):
        st.markdown("**問1** $w=z^2$ で, 直線 $x=1$ はどんな曲線に写るか。")
        st.markdown("**問2** $w=\\frac1z$ で, 円 $|z-1|=1$(原点を通る)はどんな図形に写るか。")
        if st.toggle("解答・解説を表示", key="pr_complex_fn_139"):
            st.markdown("**答1**")
            st.latex(r"z=1+iy\ \Rightarrow\ w=(1-y^2)+2iy,\quad u=1-\frac{v^2}{4}\ (\text{左に開いた放物線の全体})")
            st.markdown("**答2**")
            st.write("原点を通る円は直線に写る($z=0$ は $w=\\infty$ に写る)。$z=2$ → $w=\\frac12$, $z=1\\pm i$ → $w=\\frac{1\\mp i}{2}$ より, "
                     "**直線 $u=\\frac12$**(極座標格子で試してみよう)。")
            st.write("式で確かめると, $|z-1|=1$ に $z=\\frac1w$ を代入して $|1-w|=|w|$。$w$ は $0$ と $1$ から等しい距離にあるので, $u=\\frac12$。")


# ---------- 定義域の色付け ----------
DC = {
    "z": dict(f=lambda z: z, tex=r"f(z)=z", zp=[(0, 1)]),
    "z²": dict(f=lambda z: z ** 2, tex=r"f(z)=z^2", zp=[(0, 2)]),
    "z³ − 1": dict(f=lambda z: z ** 3 - 1, tex=r"f(z)=z^3-1",
                   zp=[(np.exp(2j * PI * k / 3), 1) for k in range(3)]),
    "1/z": dict(f=lambda z: 1 / z, tex=r"f(z)=\frac1z", zp=[(0, -1)]),
    "(z² − 1)/(z² + 1)": dict(f=lambda z: (z ** 2 - 1) / (z ** 2 + 1), tex=r"f(z)=\frac{z^2-1}{z^2+1}",
                              zp=[(1, 1), (-1, 1), (1j, -1), (-1j, -1)]),
    "(z − 1)²/(z + 1)": dict(f=lambda z: (z - 1) ** 2 / (z + 1), tex=r"f(z)=\frac{(z-1)^2}{z+1}",
                            zp=[(1, 2), (-1, -1)]),
    "z + 1/z": dict(f=lambda z: z + 1 / z, tex=r"f(z)=z+\frac1z", zp=[(1j, 1), (-1j, 1), (0, -1)]),
    "e^z": dict(f=np.exp, tex=r"f(z)=e^z", zp=[]),
    "sin z": dict(f=np.sin, tex=r"f(z)=\sin z", zp=[(k * PI, 1) for k in range(-3, 4)]),
}


def color_image(f, R, n=480):
    xs = np.linspace(-R, R, n)
    X, Y = np.meshgrid(xs, xs)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        W = f(X + 1j * Y)
    hue = (np.angle(W) / (2 * PI)) % 1.0
    lm = np.log2(np.abs(W) + 1e-300)
    val = 0.62 + 0.38 * (lm - np.floor(lm))
    rgb = hsv_to_rgb(np.nan_to_num(hue), 0.9, np.nan_to_num(val, nan=1.0))
    bad = ~np.isfinite(W)
    rgb[bad] = 1.0
    return xs, (rgb * 255).astype(np.uint8)


def tab_domain_coloring():
    st.info("各点 $z$ を, **$f(z)$ の偏角を色**, **$|f(z)|$ を明るさの縞**で塗る。"
            "零点のまわりでは色が 赤→黄→緑→青→紫 と反時計回りに回り, 極のまわりでは逆回りになる($m$ 位なら $m$ 回)。")
    c1, c2 = st.columns(2)
    name = c1.selectbox("関数", list(DC), index=4, key="dc_f")
    R = c2.slider("表示範囲 |Re z|, |Im z| ≤", 1.0, 5.0, 2.0, 0.5, key="dc_R")
    D = DC[name]
    st.latex(D["tex"])

    xs, img = color_image(D["f"], R)
    fig = px.imshow(img, x=xs, y=xs, origin="lower")

    d1, d2, d3 = st.columns(3)
    cx = d1.slider("円の中心 Re", -2.0, 2.0, 0.0, 0.1, key="dc_cx")
    cy = d2.slider("円の中心 Im", -2.0, 2.0, 0.0, 0.1, key="dc_cy")
    r = d3.slider("円の半径", 0.1, 3.0, 1.3, 0.05, key="dc_r")
    c = cx + 1j * cy
    th = np.linspace(0, 2 * PI, 6001)
    zc = c + r * np.exp(1j * th)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        wc = D["f"](zc)
    wind = (np.unwrap(np.angle(wc))[-1] - np.unwrap(np.angle(wc))[0]) / (2 * PI)
    fig.add_trace(go.Scatter(x=zc.real, y=zc.imag, mode="lines", line=dict(color="white", width=4),
                             name="円 C", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=zc.real, y=zc.imag, mode="lines", line=dict(color="black", width=1.5),
                             showlegend=False, hoverinfo="skip"))
    for p, m in D["zp"]:
        if abs(p.real) <= R and abs(p.imag) <= R:
            fig.add_trace(go.Scatter(x=[p.real], y=[p.imag], mode="markers+text",
                                     marker=dict(symbol="circle" if m > 0 else "x", size=9, color="black"),
                                     text=[f"零点({m}位)" if m > 0 else f"極({-m}位)"],
                                     textposition="top right", textfont=dict(color="black"),
                                     showlegend=False))
    layout(fig, height=560, xlab="Re z", ylab="Im z", legend=False)
    show(fig)

    inside = [(p, m) for p, m in D["zp"] if abs(p - c) < r]
    Z = sum(m for _, m in inside if m > 0)
    P = -sum(m for _, m in inside if m < 0)
    on = any(abs(abs(p - c) - r) < 0.03 for p, _ in D["zp"])
    m1, m2, m3 = st.columns(3)
    m1.metric("$C$ の内側の零点の個数 $Z$(位数も数える)", Z)
    m2.metric("$C$ の内側の極の個数 $P$(位数も数える)", P)
    m3.metric("$C$ を一周したときの色の回転数", "—" if on else f"{round(wind, 3) + 0.0:.3f}")
    st.latex(r"\text{偏角の原理:}\quad \frac{1}{2\pi i}\oint_C\frac{f'(z)}{f(z)}dz"
             r"=\frac{1}{2\pi}\Delta_C\arg f(z)=Z-P")
    st.caption("$f$ が $C$ とその内部で極以外は正則(有理型)で, $C$ の上に零点も極もないときに成り立つ。$C$ は反時計回りの単純閉曲線。")
    if on:
        st.warning("円が零点か極の上を通っています($\\dfrac{f'}{f}$ が $C$ の上で定義されない)。半径を少し変えてください。")

    with st.expander("練習問題"):
        st.markdown("**問1** $f(z)=\\dfrac{(z-1)^2}{z+1}$ で, $|z|=2$ を一周すると色は何回回るか。")
        st.markdown("**問2** $e^z$ の画像に, 色が一周する点がないのはなぜか。")
        if st.toggle("解答・解説を表示", key="pr_complex_fn_227"):
            st.markdown("**答1**")
            st.write("内側に $2$ 位の零点 $z=1$ と $1$ 位の極 $z=-1$ があるので, $Z-P=2-1=1$ より $\\mathbf{1}$ 回(反時計回り)。")
            st.markdown("**答2**")
            st.write("$e^z\\ne 0$ で極もないので, どんな閉曲線でも $Z-P=0$。"
                     "色(偏角 $=\\mathrm{Im}\\,z$)は虚軸方向に周期 $2\\pi$ で縞になる。")


# ---------- 留数定理 ----------
FR = {
    "1/z": dict(f=lambda z: 1 / z, tex=r"f(z)=\frac1z", poles=[(0, 1, "1")]),
    "1/(z² + 1)": dict(f=lambda z: 1 / (z ** 2 + 1), tex=r"f(z)=\frac{1}{z^2+1}",
                       poles=[(1j, -0.5j, "1"), (-1j, 0.5j, "1")]),
    "1/(z(z − 2))": dict(f=lambda z: 1 / (z * (z - 2)), tex=r"f(z)=\frac{1}{z(z-2)}",
                         poles=[(0, -0.5, "1"), (2, 0.5, "1")]),
    "z/(z² − 1)": dict(f=lambda z: z / (z ** 2 - 1), tex=r"f(z)=\frac{z}{z^2-1}",
                       poles=[(1, 0.5, "1"), (-1, 0.5, "1")]),
    "e^z / z²": dict(f=lambda z: np.exp(z) / z ** 2, tex=r"f(z)=\frac{e^z}{z^2}", poles=[(0, 1, "2")]),
    "sin z / z⁴": dict(f=lambda z: np.sin(z) / z ** 4, tex=r"f(z)=\frac{\sin z}{z^4}",
                       poles=[(0, -1 / 6, "3")]),
    "1/(z − 1)²": dict(f=lambda z: 1 / (z - 1) ** 2, tex=r"f(z)=\frac{1}{(z-1)^2}", poles=[(1, 0, "2")]),
    "e^{1/z}(真性特異点)": dict(f=lambda z: np.exp(1 / z), tex=r"f(z)=e^{1/z}=1+\frac1z+\frac{1}{2!z^2}+\cdots",
                            poles=[(0, 1, "真性")]),
    "z²(正則)": dict(f=lambda z: z ** 2, tex=r"f(z)=z^2", poles=[]),
}


def tab_residue():
    st.info("閉曲線 $C$ に沿った積分は, $C$ の内側にある特異点の**留数の和だけ**で決まる。"
            "$f$ は $C$ の内側の有限個の孤立特異点を除いて, $C$ とその内側で正則とする($C$ の上には特異点がない)。")
    st.latex(r"\oint_C f(z)\,dz=2\pi i\sum_{C\ \text{の内側}}\mathrm{Res}(f,\,a_k)")
    name = st.selectbox("関数", list(FR), index=1, key="cr_f")
    F = FR[name]
    st.latex(F["tex"])
    c1, c2, c3 = st.columns(3)
    cx = c1.slider("円 C の中心 Re", -3.0, 3.0, 0.0, 0.1, key="cr_cx")
    cy = c2.slider("円 C の中心 Im", -3.0, 3.0, 0.5, 0.1, key="cr_cy")
    R = c3.slider("円 C の半径", 0.1, 4.0, 1.0, 0.05, key="cr_R")
    c = cx + 1j * cy

    n = 8192
    th = np.arange(n) * 2 * PI / n
    z = c + R * np.exp(1j * th)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        integral = np.sum(F["f"](z) * 1j * R * np.exp(1j * th)) * 2 * PI / n
    rows, total = [], 0
    on = False
    for p, res, order in F["poles"]:
        d = abs(p - c)
        ins = d < R
        on |= abs(d - R) < 0.05
        if ins:
            total += res
        rows.append({"特異点 a": fmt_c(p, 3), "位数": order, "留数 Res": fmt_c(res, 4),
                     "C の内側?": "○" if ins else "×"})

    fig = go.Figure()
    tt = np.linspace(0, 2 * PI, 400)
    fig.add_trace(go.Scatter(x=(c + R * np.exp(1j * tt)).real, y=(c + R * np.exp(1j * tt)).imag,
                             mode="lines", fill="toself", fillcolor="rgba(31,119,180,0.12)",
                             line=dict(color=C1, width=3), name="C(反時計回り)"))
    for p, res, order in F["poles"]:
        ins = abs(p - c) < R
        fig.add_trace(go.Scatter(x=[np.real(p)], y=[np.imag(p)], mode="markers+text",
                                 marker=dict(symbol="x", size=14, color=C2 if ins else GRAY,
                                             line=dict(width=3)),
                                 text=[f"Res = {fmt_c(res, 3)}"], textposition="top right",
                                 showlegend=False))
    layout(fig, height=480, equal=True, xlab="Re z", ylab="Im z", xrange=(-4, 4), yrange=(-4, 4),
           legend=False)
    cA, cB = st.columns([3, 2])
    with cA:
        show(fig)
    with cB:
        if rows:
            st.dataframe(rows, hide_index=True, width="stretch")
        else:
            st.write("特異点はありません($z$ 平面全体で正則)。")
        if on or not np.isfinite(integral):
            st.warning("$C$ が特異点の上(またはすぐそば)を通っています。$C$ の上で $f$ が定義されないので, 積分は定義されない"
                       "(留数定理も使えない)。中心か半径を少し変えてください。")
        else:
            st.markdown("**数値積分**")
            st.latex(r"\oint_C f(z)\,dz\approx " + fmt_c(integral, 5).replace("−", "-"))
            st.markdown("**留数定理**")
            st.latex(r"2\pi i\sum\mathrm{Res}=" + fmt_c(2j * PI * total, 5).replace("−", "-"))
            if abs(integral - 2j * PI * total) < 1e-6 * max(1, abs(integral)):
                st.success("一致しました。")

    with st.expander("留数の求め方"):
        st.latex(r"\text{1位の極:}\ \mathrm{Res}(f,a)=\lim_{z\to a}(z-a)f(z),\qquad "
                 r"f=\frac{g}{h}\ \text{なら}\ \frac{g(a)}{h'(a)}")
        st.latex(r"m\text{位の極:}\ \mathrm{Res}(f,a)=\frac{1}{(m-1)!}\lim_{z\to a}\frac{d^{m-1}}{dz^{m-1}}"
                 r"\left\{(z-a)^mf(z)\right\}")
        st.write("一般には, ローラン展開 $f(z)=\\sum c_n(z-a)^n$ の $c_{-1}$ が留数。"
                 "例:$\\frac{\\sin z}{z^4}=\\frac{1}{z^3}-\\frac{1}{6z}+\\cdots$ より $-\\frac16$, "
                 "$e^{1/z}=1+\\frac1z+\\frac{1}{2z^2}+\\cdots$(真性特異点)は $\\frac1z$ の係数 $1$。")
    with st.expander("練習問題"):
        st.markdown("**問1** $\\displaystyle\\oint_{|z|=2}\\frac{z}{z^2-1}dz$ を求めよ。")
        st.markdown("**問2** $\\displaystyle\\oint_{|z|=1}\\frac{e^z}{z^2}dz$ を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_complex_fn_321"):
            st.markdown("**答1** $z=\\pm1$ はどちらも $1$ 位の極で, $|z|=2$ の内側にある。$\\dfrac{g(a)}{h'(a)}=\\dfrac{a}{2a}$ より")
            st.latex(r"\mathrm{Res}(1)=\frac{1}{2},\ \mathrm{Res}(-1)=\frac{-1}{-2}=\frac12\ \Rightarrow\ "
                     r"2\pi i\left(\frac12+\frac12\right)=2\pi i")
            st.markdown("**答2** 内側の特異点は $z=0$($2$ 位の極)だけ。$e^z=1+z+\\frac{z^2}{2}+\\cdots$ を $z^2$ で割ると")
            st.latex(r"\frac{e^z}{z^2}=\frac{1}{z^2}+\frac1z+\frac12+\cdots\ \Rightarrow\ \mathrm{Res}=1,"
                     r"\ \ \oint=2\pi i")


# ---------- 実積分 ----------
RI = {
    "1/(x² + 1)": dict(f=lambda z: 1 / (z ** 2 + 1), poles=[(1j, 1 / 2j)], exact=PI,
                       tex=r"\int_{-\infty}^{\infty}\frac{dx}{x^2+1}", ans=r"\pi"),
    "1/(x² + 1)²": dict(f=lambda z: 1 / (z ** 2 + 1) ** 2, poles=[(1j, 1 / 4j)], exact=PI / 2,
                        tex=r"\int_{-\infty}^{\infty}\frac{dx}{(x^2+1)^2}", ans=r"\frac{\pi}{2}"),
    "1/(x⁴ + 1)": dict(f=lambda z: 1 / (z ** 4 + 1),
                       poles=[(np.exp(1j * PI / 4), -np.exp(1j * PI / 4) / 4),
                              (np.exp(3j * PI / 4), -np.exp(3j * PI / 4) / 4)],
                       exact=PI / np.sqrt(2), tex=r"\int_{-\infty}^{\infty}\frac{dx}{x^4+1}",
                       ans=r"\frac{\pi}{\sqrt2}"),
    "cos x/(x² + 1)": dict(f=lambda z: np.exp(1j * z) / (z ** 2 + 1), poles=[(1j, np.exp(-1) / 2j)],
                           exact=PI / np.e, tex=r"\int_{-\infty}^{\infty}\frac{\cos x}{x^2+1}dx"
                           r"=\mathrm{Re}\int_{-\infty}^{\infty}\frac{e^{ix}}{x^2+1}dx",
                           ans=r"\frac{\pi}{e}"),
}


def _pieces(F, R):
    x = np.linspace(-R, R, 40001)
    line = trapz(F["f"](x + 0j), x)
    th = np.linspace(0, PI, 20001)
    z = R * np.exp(1j * th)
    arc = trapz(F["f"](z) * 1j * z, th)
    return line, arc


def tab_real_integral():
    st.info("実軸上の積分を, 上半平面の半円をつけた閉曲線の積分に変え, 留数定理で求める。"
            "半径 $R\\to\\infty$ で半円部分の積分が $0$ になるのがポイント"
            "(実軸上に極がないとする。有理関数なら分母の次数が分子の次数より $2$ 以上大きいとき。$e^{iz}$ がつくときは $1$ 以上でよい:ジョルダンの補題。証明は「② ラプラス変換」の「発展1. ブロムウィッチ積分と留数による逆変換」)。")
    name = st.selectbox("求める積分", list(RI), key="ri_f")
    F = RI[name]
    R = st.slider("半円の半径 R", 1.1, 30.0, 3.0, 0.1, key="ri_R")
    total = 2j * PI * sum(r for _, r in F["poles"])
    st.latex(F["tex"] + "=" + F["ans"] + rf"\approx {F['exact']:.6f}")
    if name.startswith("cos"):
        st.caption("$\\cos z$ は上半平面で大きくなる($|\\cos iy|=\\cosh y$)ので, $f(z)=\\dfrac{e^{iz}}{z^2+1}$ を積分して実部をとる"
                   "($|e^{iz}|=e^{-y}\\le1$)。")

    line, arc = _pieces(F, R)
    fig = go.Figure()
    tt = np.linspace(0, PI, 300)
    fig.add_trace(go.Scatter(x=np.r_[-R, R, R * np.cos(tt)], y=np.r_[0, 0, R * np.sin(tt)],
                             mode="lines", fill="toself", fillcolor="rgba(31,119,180,0.10)",
                             line=dict(color=C1, width=3), name="閉曲線"))
    for p, r in F["poles"]:
        fig.add_trace(go.Scatter(x=[p.real], y=[p.imag], mode="markers+text",
                                 marker=dict(symbol="x", size=13, color=C2, line=dict(width=3)),
                                 text=[f"Res = {fmt_c(r, 3)}"], textposition="top right", showlegend=False))
    lim = max(R * 1.1, 2)
    layout(fig, height=360, equal=True, xlab="Re z", ylab="Im z", xrange=(-lim, lim),
           yrange=(-0.2 * lim, lim), legend=False)

    cA, cB = st.columns([3, 2])
    with cA:
        show(fig)
    with cB:
        st.latex(rf"\int_{{-R}}^{{R}}f(x)\,dx={np.real(line):.6f}")
        st.latex(r"\int_{C_R}f(z)\,dz=" + fmt_c(arc, 6).replace("−", "-"))
        st.latex(r"\text{合計}=" + fmt_c(line + arc, 6).replace("−", "-"))
        st.latex(r"2\pi i\sum\mathrm{Res}=" + fmt_c(total, 6).replace("−", "-"))
        st.caption("$R>1$(上半平面の極を内側に含む)なら, どの $R$ でも「合計」は留数定理の値に一致。$R$ を大きくすると半円の寄与が消え, "
                   "実軸上の積分だけが残る。")

    Rs = np.linspace(1.2, 30, 60)
    arcs = [abs(_pieces(F, r)[1]) for r in Rs]
    fig = go.Figure(go.Scatter(x=Rs, y=arcs, mode="lines", line=dict(color=C2), name="|半円の積分|"))
    fig.add_trace(go.Scatter(x=[R], y=[abs(arc)], mode="markers", marker=dict(size=10, color=C2),
                             name="いまの R"))
    layout(fig, title="半円部分の積分の大きさ → 0", xlab="R", height=300, yrange=(0, max(arcs) * 1.1))
    show(fig)

    with st.expander("練習問題"):
        st.markdown("**問1** $\\displaystyle\\int_{-\\infty}^{\\infty}\\frac{dx}{x^2+1}=\\pi$ を留数定理で示せ。")
        if st.toggle("解答・解説を表示", key="pr_complex_fn_399"):
            st.markdown("**答1** $R>1$ とし, 実軸上の $-R$ から $R$ までと, 上半平面の半円 $C_R$ をつないだ閉曲線を反時計回りに回る。"
                        "$z=\\pm i$ のうち内側にあるのは $z=i$ だけなので, 留数定理より")
            st.latex(r"\int_{-R}^{R}\frac{dx}{x^2+1}+\int_{C_R}\frac{dz}{z^2+1}=2\pi i\,\mathrm{Res}\left(\frac{1}{z^2+1},\,i\right)=2\pi i\cdot\frac{1}{2i}=\pi")
            st.write("半円上では $|z^2+1|\\ge|z|^2-1=R^2-1$ なので $\\left|\\int_{C_R}\\right|\\le \\pi R\\cdot\\dfrac{1}{R^2-1}\\to 0$。$R\\to\\infty$ とすると, 実軸上の積分だけが残って $\\pi$ になる。")


# ============================================================
# 5++. 実積分への応用(長方形の積分路)
# ============================================================
RECT = {
    "e^{sx}/(1+e^x)(ガンマ関数の相補公式)": dict(h=2 * PI, tex=r"\int_{-\infty}^{\infty}\frac{e^{sx}}{1+e^x}\,dx", ans=r"\frac{\pi}{\sin\pi s}",
                                         f=lambda z, s: np.exp(s * z) / (1 + np.exp(z)), pole=1j * PI, res=lambda s: -np.exp(1j * PI * s),
                                         shift=lambda s: np.exp(2j * PI * s), exact=lambda s: PI / np.sin(PI * s), uses_s=True),
    "1/cosh x": dict(h=PI, tex=r"\int_{-\infty}^{\infty}\frac{dx}{\cosh x}", ans=r"\pi",
                     f=lambda z, s: 1 / np.cosh(z), pole=1j * PI / 2, res=lambda s: -1j, shift=lambda s: -1.0 + 0j,
                     exact=lambda s: PI, uses_s=False),
}


def rect_sides(F, s, R, n=4001):
    """長方形 −R → R → R + ih → −R + ih → −R の4辺の積分(反時計回り)"""
    h = F["h"]
    x = np.linspace(-R, R, n)
    y = np.linspace(0, h, n)
    f = lambda z: F["f"](z, s)  # noqa: E731
    bottom = trapz(f(x + 0j), x)
    right = trapz(f(R + 1j * y) * 1j, y)
    top = -trapz(f(x + 1j * h), x)
    left = -trapz(f(-R + 1j * y) * 1j, y)
    return complex(bottom), complex(right), complex(top), complex(left)


def _sci(x):
    """1.40e-01 を 1.40\\times10^{-1} に"""
    m, e = f"{x:.2e}".split("e")
    return rf"{m}\times10^{{{int(e)}}}"


def tab_rect_integral():
    st.info("半円の代わりに**長方形**の積分路を使う方法。$e^z$ が周期 $2\\pi i$ をもつことを使うと, 上の辺の積分が下の辺(求めたい実積分)の定数倍になる。"
            "⑦ 特殊関数の「ガンマ関数の相補公式」$\\Gamma(s)\\Gamma(1-s)=\\dfrac{\\pi}{\\sin\\pi s}$ の証明の最後の段階がこの計算である。")
    name = st.selectbox("求める積分", list(RECT), key="rc_f")
    F = RECT[name]
    c = st.columns(2)
    s = c[0].slider("s(0 < s < 1)", 0.05, 0.95, 0.3, 0.05, key="rc_s") if F["uses_s"] else 0.0
    R = c[1].slider("長方形の横の長さの半分 R", 1.0, 20.0, 4.0, 0.5, key="rc_R")
    st.latex(F["tex"] + "=" + F["ans"] + rf"\approx {F['exact'](s):.6f}" if F["uses_s"] else F["tex"] + "=" + F["ans"])
    h = F["h"]
    b, r_, t, l_ = rect_sides(F, s, R)
    res = F["res"](s)
    fig = go.Figure(go.Scatter(x=[-R, R, R, -R, -R], y=[0, 0, h, h, 0], mode="lines", fill="toself", fillcolor="rgba(31,119,180,0.10)",
                               line=dict(color=C1, width=3), name="長方形"))
    for (x0, y0), (x1, y1), lab in [((-R / 2, 0), (R / 2, 0), "下の辺"), ((R, h * 0.3), (R, h * 0.7), "右の辺"),
                                     ((R / 2, h), (-R / 2, h), "上の辺"), ((-R, h * 0.7), (-R, h * 0.3), "左の辺")]:
        fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=3,
                           arrowsize=1.5, arrowwidth=2, arrowcolor=C1, text="")
    p = F["pole"]
    fig.add_trace(go.Scatter(x=[p.real], y=[p.imag], mode="markers+text", marker=dict(symbol="x", size=13, color=C2, line=dict(width=3)),
                             text=[f"極 z = {'πi' if h > 4 else 'πi/2'}"], textposition="top right", showlegend=False))
    layout(fig, height=330, xlab="Re z", ylab="Im z", legend=False, xrange=(-R * 1.15 - 0.5, R * 1.15 + 0.5), yrange=(-1, h + 1.2))
    cA, cB = st.columns([3, 2])
    with cA:
        show(fig)
    with cB:
        st.latex(r"\text{下}=" + fmt_c(b, 5).replace("−", "-"))
        st.latex(r"\text{右}=" + fmt_c(r_, 5).replace("−", "-"))
        st.latex(r"\text{上}=" + fmt_c(t, 5).replace("−", "-"))
        st.latex(r"\text{左}=" + fmt_c(l_, 5).replace("−", "-"))
        st.latex(r"\text{合計}=" + fmt_c(b + r_ + t + l_, 5).replace("−", "-"))
        st.latex(r"2\pi i\,\mathrm{Res}=" + fmt_c(2j * PI * res, 5).replace("−", "-"))
        st.caption("どの $R$ でも合計は留数定理の値に一致する。$R$ を大きくすると縦の辺が $0$ に近づき, "
                   "上の辺は下の辺の定数倍になる。")
    Rs = np.linspace(1, 20, 40)
    sides = [rect_sides(F, s, rr, 1201) for rr in Rs]
    fig = go.Figure(go.Scatter(x=Rs, y=[abs(v[1]) + abs(v[3]) for v in sides], line=dict(color=C2), name="|右| + |左|"))
    layout(fig, title="縦の辺の積分の大きさ → 0", xlab="R", height=260)
    show(fig)

    st.subheader("計算の流れ(途中の式を省かずに)")
    hyperbolic.note(complex_=True)
    if F["uses_s"]:
        rect_detail_exp(s, R)
    else:
        rect_detail_cosh(R)

    with st.expander("練習問題"):
        st.markdown("**問1** $s=\\frac12$ のとき, $\\displaystyle\\int_{-\\infty}^{\\infty}\\frac{e^{x/2}}{1+e^x}\\,dx$ を求めよ。また $t=e^{x/2}$ と置換して直接計算し, 比べよ。")
        st.markdown("**問2** $\\dfrac{1}{\\cosh z}$ の $z=\\dfrac{\\pi i}{2}$ での留数を求めよ。")
        st.markdown("**問3** $1+e^z=0$ を満たす $z$ のうち, $0<\\mathrm{Im}\\,z<4\\pi$ にあるものをすべて求めよ。")
        st.markdown("**問4** $f(z)=\\dfrac{e^{sz}}{1+e^z}$ の $z=3\\pi i$ での留数を求めよ。")
        if st.toggle("解答・解説を表示", key="pr_rc"):
            st.markdown("**答1** $\\dfrac{\\pi}{\\sin\\frac\\pi2}=\\pi$。$t=e^{x/2}$ とすると $dx=\\dfrac{2\\,dt}{t}$ で $\\int_0^\\infty\\dfrac{t}{1+t^2}\\cdot\\dfrac{2}{t}dt=2\\cdot\\dfrac\\pi2=\\pi$。")
            st.markdown("**答2** $\\cosh\\frac{\\pi i}{2}=\\cos\\frac\\pi2=0$, $\\sinh\\frac{\\pi i}{2}=i\\sin\\frac\\pi2=i\\neq0$ なので $1$ 位の極。$\\dfrac{1}{(\\cosh z)^{\\prime}}=\\dfrac{1}{\\sinh z}$ に $z=\\dfrac{\\pi i}{2}$ を代入して $\\dfrac{1}{i\\sin\\frac\\pi2}=-i$。")
            st.markdown("**答3** $e^z=-1$ より, 絶対値から $\\mathrm{Re}\\,z=0$, 偏角から $\\mathrm{Im}\\,z=\\pi+2k\\pi$。範囲内は $z=\\pi i,\\ 3\\pi i$ の2つ。")
            st.markdown("**答4** $(1+e^z)^{\\prime}=e^z$ で, $e^{3\\pi i}=-1$。$\\mathrm{Res}=\\dfrac{e^{3\\pi is}}{e^{3\\pi i}}=-e^{3\\pi is}$"
                        "(長方形の高さを $4\\pi$ にすると, この極も内部に入る)。")


def _res_table(f, a, res):
    """(z − a) f(z) が z → a で留数に近づくことを数値で示す表"""
    rows = []
    for eps in (0.1, 0.01, 0.001):
        z = a + eps
        rows.append({"z − a": f"{eps:g}", "(z − a) f(z)": fmt_c((z - a) * f(z), 6), "留数": fmt_c(res, 6)})
    st.dataframe(rows, hide_index=True)


def rect_detail_exp(s, R):
    """∫ e^{sx}/(1+e^x) dx を長方形の積分路で求める計算(途中の式つき)。⑦ のページからも呼ぶ"""
    F = RECT[list(RECT)[0]]
    f = lambda z: F["f"](z, s)  # noqa: E731
    I = r"I_R=\int_{-R}^{R}\frac{e^{sx}}{1+e^x}\,dx"
    st.markdown("$f(z)=\\dfrac{e^{sz}}{1+e^z}$($0<s<1$)を, 頂点が $-R,\\ R,\\ R+2\\pi i,\\ -R+2\\pi i$ の長方形の周に沿って, 反時計回りに積分する。"
                "下の辺の積分を $" + I + "$ とおく。")

    st.markdown("**手順0 使う式の確認**  $z=x+iy$ のとき, オイラーの公式から")
    st.latex(r"e^{z}=e^{x}(\cos y+i\sin y),\qquad |e^{z}|=e^{x},\qquad e^{\pi i}=-1,\qquad e^{2\pi i}=1,\qquad e^{z+2\pi i}=e^{z}")
    st.markdown("$e^{sz}=e^{sx}(\\cos sy+i\\sin sy)$ で, $|e^{sz}|=e^{sx}$。"
                "($t^{s-1}$ のような多価関数ではないので, 枝の選び方を気にしなくてよい。これが $t=e^x$ と置換した理由である。)")

    st.markdown("**手順1 極を探す**  分母 $1+e^z=0$, つまり $e^z=-1$ を解く。$e^x(\\cos y+i\\sin y)=-1$ の絶対値を比べて $e^x=1$, よって $x=0$。"
                "残りは $\\cos y=-1,\\ \\sin y=0$ なので $y=\\pi+2k\\pi$($k$ は整数)。")
    st.latex(r"1+e^z=0\iff z=(2k+1)\pi i\qquad(\dots,\ -\pi i,\ \pi i,\ 3\pi i,\ \dots)")
    st.markdown("このうち長方形($0\\le\\mathrm{Im}\\,z\\le2\\pi$)の内部にあるのは $z=\\pi i$ だけで, 周の上($\\mathrm{Im}\\,z=0,\\ 2\\pi$)には極がない。"
                "分子 $e^{sz}$ は $0$ にならないので, $z=\\pi i$ は本当に極である。")

    st.markdown("**手順2 留数を求める(方法A:公式)**  $f=\\dfrac{g}{h}$, $g(z)=e^{sz}$, $h(z)=1+e^z$ とおく。$h(\\pi i)=0$ だから")
    st.latex(r"(z-\pi i)f(z)=\frac{g(z)}{\dfrac{h(z)-h(\pi i)}{z-\pi i}}\ \xrightarrow{\ z\to\pi i\ }\ \frac{g(\pi i)}{h'(\pi i)}")
    st.markdown("$h'(z)=e^z$ より $h'(\\pi i)=e^{\\pi i}=-1\\neq0$。分母が $0$ にならないので, この極限は有限で $z=\\pi i$ は**1位の極**。")
    st.latex(r"\mathrm{Res}(f,\pi i)=\frac{g(\pi i)}{h'(\pi i)}=\frac{e^{s\pi i}}{e^{\pi i}}=\frac{e^{\pi is}}{-1}=-e^{\pi is}")
    st.markdown("**手順2' 留数を求める(方法B:ローラン展開)**  $w=z-\\pi i$ とおくと $e^z=e^{\\pi i}e^w=-e^w$ なので")
    st.latex(r"1+e^z=1-e^w=-w\left(1+\frac w2+\frac{w^2}{6}+\cdots\right),\qquad e^{sz}=e^{\pi is}e^{sw}=e^{\pi is}\left(1+sw+\cdots\right)")
    st.latex(r"f(z)=-\frac{e^{\pi is}}{w}\cdot\frac{1+sw+\cdots}{1+\frac w2+\cdots}=-\frac{e^{\pi is}}{w}\left(1+\left(s-\frac12\right)w+\cdots\right)"
             r"=\frac{-e^{\pi is}}{z-\pi i}+(\text{正則な部分})")
    st.markdown("$\\dfrac{1}{z-\\pi i}$ の係数 $c_{-1}=-e^{\\pi is}$ が留数で, 方法Aと一致する。"
                f"数値でも, $z\\to\\pi i$ で $(z-\\pi i)f(z)$ が留数に近づく($s={s:g}$)。")
    _res_table(f, 1j * PI, -np.exp(1j * PI * s))

    st.markdown("**手順3 留数定理**  長方形の内部の極は $z=\\pi i$ だけなので")
    st.latex(r"\int_{\text{下}}+\int_{\text{右}}+\int_{\text{上}}+\int_{\text{左}}=2\pi i\cdot\mathrm{Res}(f,\pi i)=-2\pi i\,e^{\pi is}")

    st.markdown("**手順4 上の辺**  $z=x+2\\pi i$ と表すと, 向きは $x=R$ から $x=-R$ へ, $dz=dx$。$e^{x+2\\pi i}=e^x$, $e^{s(x+2\\pi i)}=e^{2\\pi is}e^{sx}$ より")
    st.latex(r"f(x+2\pi i)=\frac{e^{2\pi is}e^{sx}}{1+e^{x}}=e^{2\pi is}f(x)"
             r"\quad\Longrightarrow\quad\int_{\text{上}}=\int_{R}^{-R}e^{2\pi is}f(x)\,dx=-e^{2\pi is}I_R")
    st.markdown("分母は $2\\pi i$ ずらしても変わらないが, 分子は $e^{2\\pi is}$ 倍になる。$0<s<1$ では $e^{2\\pi is}\\neq1$ なので, 上下の辺が打ち消し合わずに残る。")

    st.markdown("**手順5 縦の辺を評価する**  右の辺は $z=R+iy$($y:0\\to2\\pi$), $dz=i\\,dy$。"
                "分子は $|e^{s(R+iy)}|=e^{sR}$, 分母は三角不等式 $|a+b|\\ge|a|-|b|$ から $|1+e^{R+iy}|\\ge|e^{R+iy}|-1=e^R-1$。")
    st.latex(r"\left|\int_{\text{右}}\right|\le\int_0^{2\pi}|f(R+iy)|\,dy\le2\pi\cdot\frac{e^{sR}}{e^R-1}=2\pi\cdot\frac{e^{-(1-s)R}}{1-e^{-R}}\ \xrightarrow{R\to\infty}\ 0\qquad(1-s>0)")
    st.markdown("左の辺は $z=-R+iy$。$|e^{s(-R+iy)}|=e^{-sR}$, $|1+e^{-R+iy}|\\ge1-e^{-R}$ から")
    st.latex(r"\left|\int_{\text{左}}\right|\le2\pi\cdot\frac{e^{-sR}}{1-e^{-R}}\ \xrightarrow{R\to\infty}\ 0\qquad(s>0)")
    _, r_, _, l_ = rect_sides(F, s, R)
    st.caption(f"$s={s:g},\\ R={R:g}$ では, $|\\text{{右}}|\\approx{_sci(abs(r_))}\\le{_sci(2 * PI * np.exp(-(1 - s) * R) / (1 - np.exp(-R)))}$, "
               f"$|\\text{{左}}|\\approx{_sci(abs(l_))}\\le{_sci(2 * PI * np.exp(-s * R) / (1 - np.exp(-R)))}$。"
               "$s$ が $0$ や $1$ に近いと, 片方の辺はゆっくりしか $0$ に近づかない。")

    st.markdown("**手順6 $R\\to\\infty$**  手順3の式に手順4, 5を入れると $I_R-e^{2\\pi is}I_R+(\\text{縦の辺})=-2\\pi i\\,e^{\\pi is}$。$R\\to\\infty$ として")
    st.latex(r"(1-e^{2\pi is})\,I=-2\pi i\,e^{\pi is},\qquad I=\int_{-\infty}^{\infty}\frac{e^{sx}}{1+e^x}\,dx")
    st.markdown("**手順7 式変形**  左辺の係数から $e^{\\pi is}$ をくくり出し, $e^{i\\theta}-e^{-i\\theta}=2i\\sin\\theta$ を使う。")
    st.latex(r"1-e^{2\pi is}=e^{\pi is}\left(e^{-\pi is}-e^{\pi is}\right)=-2i\,e^{\pi is}\sin\pi s")
    st.latex(r"I=\frac{-2\pi i\,e^{\pi is}}{-2i\,e^{\pi is}\sin\pi s}=\frac{\pi}{\sin\pi s}")
    st.caption("$0<s<1$ では $\\sin\\pi s>0$ なので, 割り算ができ, 答えは正の実数になる(被積分関数が正であることと合う)。")


def rect_detail_cosh(R):
    """∫ dx/cosh x を高さ π の長方形で求める計算(途中の式つき)"""
    F = RECT["1/cosh x"]
    f = lambda z: F["f"](z, 0.0)  # noqa: E731
    st.markdown("$f(z)=\\dfrac{1}{\\cosh z}$ を, 頂点が $-R,\\ R,\\ R+\\pi i,\\ -R+\\pi i$ の長方形の周に沿って積分する。"
                "$\\cosh z=\\dfrac{e^z+e^{-z}}{2}$, $\\sinh z=\\dfrac{e^z-e^{-z}}{2}$, $(\\cosh z)^{\\prime}=\\sinh z$ を使う。")
    st.markdown("**手順1 極を探す**  $\\cosh z=0\\iff e^z=-e^{-z}\\iff e^{2z}=-1$。$e^{2z}=-1$ は $2z=(2k+1)\\pi i$ と同じなので")
    st.latex(r"\cosh z=0\iff z=\frac{(2k+1)\pi i}{2}\qquad\left(\dots,\ -\frac{\pi i}{2},\ \frac{\pi i}{2},\ \frac{3\pi i}{2},\ \dots\right)")
    st.markdown("高さ $\\pi$ の長方形の内部にあるのは $z=\\dfrac{\\pi i}{2}$ だけ。")
    st.markdown("**手順2 留数**  $h(z)=\\cosh z$ とすると $h'\\left(\\frac{\\pi i}{2}\\right)=\\sinh\\frac{\\pi i}{2}=\\dfrac{e^{\\pi i/2}-e^{-\\pi i/2}}{2}=\\dfrac{i-(-i)}{2}=i\\neq0$ なので1位の極で")
    st.latex(r"\mathrm{Res}\left(f,\frac{\pi i}{2}\right)=\frac{1}{\sinh\frac{\pi i}{2}}=\frac1i=-i")
    st.markdown("(ローラン展開では $w=z-\\frac{\\pi i}{2}$ として $\\cosh z=\\cosh\\frac{\\pi i}{2}\\cosh w+\\sinh\\frac{\\pi i}{2}\\sinh w=i\\left(w+\\frac{w^3}{6}+\\cdots\\right)$ "
                "なので $f=\\dfrac{1}{iw}(1-\\cdots)$, $c_{-1}=\\frac1i=-i$。)")
    _res_table(f, 1j * PI / 2, -1j)
    st.markdown("**手順3 上の辺**  $\\cosh(x+\\pi i)=\\dfrac{e^xe^{\\pi i}+e^{-x}e^{-\\pi i}}{2}=-\\cosh x$。向きは $x=R$ から $-R$ へなので")
    st.latex(r"\int_{\text{上}}=\int_{R}^{-R}\frac{dx}{-\cosh x}=\int_{-R}^{R}\frac{dx}{\cosh x}=I_R")
    st.markdown("**手順4 縦の辺**  $|\\cosh(R+iy)|\\ge\\dfrac{|e^{R+iy}|-|e^{-R-iy}|}{2}=\\dfrac{e^R-e^{-R}}{2}=\\sinh R$ より")
    st.latex(r"\left|\int_{\text{右}}\right|\le\frac{\pi}{\sinh R}\ \xrightarrow{R\to\infty}\ 0")
    _, r_, _, l_ = rect_sides(F, 0.0, R)
    st.caption(f"$R={R:g}$ では $|\\text{{右}}|\\approx{_sci(abs(r_))}\\le\\dfrac{{\\pi}}{{\\sinh R}}\\approx{_sci(PI / np.sinh(R))}$。左の辺も同じ評価になる。")
    st.markdown("**手順5 まとめ**  $I_R+(\\text{右})+I_R+(\\text{左})=2\\pi i\\cdot(-i)=2\\pi$ で $R\\to\\infty$ として")
    st.latex(r"2I=2\pi\quad\Longrightarrow\quad\int_{-\infty}^{\infty}\frac{dx}{\cosh x}=\pi")

