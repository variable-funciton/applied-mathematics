"""演習・試験の図:同じ仕様(dict)から、Web 用の plotly 図と LaTeX 用の TikZ を作る

仕様の例
  {"kind": "polygon", "pts": [(0,0),(3,0),(3,4),(0,4)], "labels": ["O","A_0","A_1","A_2"]}
  {"kind": "sector", "R": 1, "deg": 60, "labels": ["O","A","B"]}
  {"kind": "curve3d", "pts": [[x...],[y...],[z...]]}      (Web のみ。LaTeX には出さない)
  {"kind": "cylinder3d", "a": 2, "h": 3} / {"kind": "cone3d", "h": 2} / {"kind": "torus3d", "R": 3, "r": 1}
      (曲面の面積分。トーラスは正射影で輪郭線を計算し, 隠れる線を破線にする)
"""
import math

import numpy as np
import plotly.graph_objects as go

from common import layout

ANG_TEX = {30: r"\frac{\pi}{6}", 45: r"\frac{\pi}{4}", 60: r"\frac{\pi}{3}", 90: r"\frac{\pi}{2}",
           120: r"\frac{2\pi}{3}", 180: r"\pi"}


def _boundary(spec, n=60):
    """反時計回りの境界の点列"""
    if spec["kind"] == "polygon":
        P = list(spec["pts"]) + [spec["pts"][0]]
        return np.array(P, float)
    R, th = spec["R"], math.radians(spec["deg"])
    arc = [(R * math.cos(t), R * math.sin(t)) for t in np.linspace(0, th, n)]
    return np.array([(0, 0)] + arc + [(0, 0)], float)


def _corners(spec):
    if spec["kind"] == "polygon":
        return [tuple(p) for p in spec["pts"]]
    R, th = spec["R"], math.radians(spec["deg"])
    return [(0, 0), (R, 0), (R * math.cos(th), R * math.sin(th))]


def _edges(spec):
    """向きの矢印をつける辺(始点, 終点)"""
    c = _corners(spec)
    if spec["kind"] == "polygon":
        return [(c[i], c[(i + 1) % len(c)]) for i in range(len(c))]
    R, th = spec["R"], math.radians(spec["deg"])
    mid = th / 2
    return [(c[0], c[1]), ((R * math.cos(mid - 0.05), R * math.sin(mid - 0.05)), (R * math.cos(mid + 0.05), R * math.sin(mid + 0.05))),
            (c[2], c[0])]


def _extent(spec):
    pts = np.array(_corners(spec), float)
    hi = max(1.0, float(np.ceil(pts.max()))) + 1
    lo = min(0.0, float(np.floor(pts.min()))) - 1
    return lo, hi


def plotly_fig(spec, height=420):
    if spec is None:
        return None
    if spec["kind"] == "curve2d":
        x, y = spec["pts"]
        m = max(max(map(abs, x)), max(map(abs, y))) * 1.2 + 0.2
        fig = go.Figure(go.Scatter(x=x, y=y, mode="lines", fill="toself", fillcolor="rgba(31,119,180,0.15)",
                                   line=dict(color="black", width=3), name="C"))
        k = len(x) // 8
        fig.add_annotation(x=x[k + 1], y=y[k + 1], ax=x[k - 1], ay=y[k - 1], xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=3, arrowsize=1.6, arrowwidth=2, arrowcolor="#d62728", text="")
        fig.update_xaxes(zeroline=True, zerolinecolor="black", zerolinewidth=2)
        fig.update_yaxes(zeroline=True, zerolinecolor="black", zerolinewidth=2)
        layout(fig, height=height, equal=True, xlab="x", ylab="y", xrange=(-m, m), yrange=(-m, m), legend=False)
        return fig
    if spec["kind"] == "curve3d":
        x, y, z = spec["pts"]
        fig = go.Figure(go.Scatter3d(x=x, y=y, z=z, mode="lines", line=dict(color="#d62728", width=6), name="C"))
        fig.add_trace(go.Scatter3d(x=[x[0], x[-1]], y=[y[0], y[-1]], z=[z[0], z[-1]], mode="markers+text",
                                   text=["始点", "終点"], marker=dict(size=4, color="black"), name="端点"))
        fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), scene=dict(aspectmode="data"),
                          showlegend=False)
        return fig
    B = _boundary(spec)
    lo, hi = _extent(spec)
    fig = go.Figure(go.Scatter(x=B[:, 0], y=B[:, 1], mode="lines", fill="toself", fillcolor="rgba(31,119,180,0.15)",
                               line=dict(color="black", width=3), name="C", hoverinfo="skip"))
    for (p, q) in _edges(spec):
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        fig.add_annotation(x=m[0] + (q[0] - p[0]) * 0.08, y=m[1] + (q[1] - p[1]) * 0.08,
                           ax=m[0] - (q[0] - p[0]) * 0.08, ay=m[1] - (q[1] - p[1]) * 0.08,
                           xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=3, arrowsize=1.6,
                           arrowwidth=2, arrowcolor="#d62728", text="")
    for (x, y), lab in zip(_corners(spec), spec["labels"]):
        fig.add_annotation(x=x, y=y, text=_html(lab), showarrow=False, xshift=-14 if x <= 0 else 14,
                           yshift=-14 if y <= 0 else 14, font=dict(size=18))
    C = np.array(_corners(spec), float)
    fig.add_trace(go.Scatter(x=C[:, 0], y=C[:, 1], mode="markers", marker=dict(color="black", size=7), hoverinfo="skip"))
    if spec["kind"] == "sector":
        fig.add_annotation(x=0.35 * spec["R"] * math.cos(math.radians(spec["deg"] / 2)) + 0.05 * spec["R"],
                           y=0.35 * spec["R"] * math.sin(math.radians(spec["deg"] / 2)),
                           text=f"{spec['deg']}°", showarrow=False, font=dict(size=14))
    step = 1 if hi - lo <= 9 else 2
    fig.update_xaxes(dtick=step, zeroline=True, zerolinecolor="black", zerolinewidth=2, showgrid=True)
    fig.update_yaxes(dtick=step, zeroline=True, zerolinecolor="black", zerolinewidth=2, showgrid=True)
    if spec["kind"] == "sector" and spec["R"] <= 2:
        fig.update_xaxes(dtick=0.5)
        fig.update_yaxes(dtick=0.5)
        lo, hi = -0.25 * spec["R"], 1.4 * spec["R"]
    layout(fig, height=height, equal=True, xlab="x", ylab="y", xrange=(lo, hi), yrange=(lo, hi), legend=False)
    return fig


def _html(lab):
    """A_0 → A<sub>0</sub>"""
    if "_" in lab:
        a, b = lab.split("_", 1)
        return f"{a}<sub>{b.strip('{}')}</sub>"
    return lab


def _tikz_label(lab):
    return r"$\mathrm{" + lab.split("_")[0] + "}" + ("_{" + lab.split("_", 1)[1].strip("{}") + "}" if "_" in lab else "") + "$"


def tikz(spec):
    """方眼つきの図(数学IB の道路網の図と同じく tikzpicture で描く)"""
    if spec is None or spec["kind"] == "curve3d":
        return ""
    if spec["kind"] == "curve2d":
        x, y = spec["pts"]
        m = math.ceil(max(max(map(abs, x)), max(map(abs, y)))) + 1
        sc = 4.0 / (2 * m)
        coords = " ".join(f"({a:.3f},{b:.3f})" for a, b in zip(x[::4], y[::4])) + f" ({x[0]:.3f},{y[0]:.3f})"
        k = len(x) // 8
        return "\n".join([r"\begin{center}", rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
                          rf"  \draw[step=1, gray!35, very thin] ({-m},{-m}) grid ({m},{m});",
                          rf"  \draw[->, thick] ({-m},0) -- ({m + 0.4},0) node[right] {{$x$}};",
                          rf"  \draw[->, thick] (0,{-m}) -- (0,{m + 0.4}) node[above] {{$y$}};",
                          rf"  \draw[very thick, fill=blue!8] plot coordinates {{{coords}}};",
                          rf"  \draw[-latex, very thick, red] ({x[k - 1]:.3f},{y[k - 1]:.3f}) -- ({x[k + 1]:.3f},{y[k + 1]:.3f});",
                          r"\end{tikzpicture}", r"\end{center}"])
    lo, hi = _extent(spec)
    if spec["kind"] == "sector":
        R = spec["R"]
        lo, hi = -0.25 * R, 1.35 * R
        sc = 4.0 / (hi - lo)
        grid = R / 4
    else:
        sc = min(0.6, 5.0 / (hi - lo))
        grid = 1
    out = [r"\begin{center}", rf"\begin{{tikzpicture}}[scale={sc:.3g}, baseline=(current bounding box.center)]",
           rf"  \draw[step={grid:g}, gray!35, very thin] ({lo:g},{lo:g}) grid ({hi:g},{hi:g});",
           rf"  \draw[->, thick] ({lo:g},0) -- ({hi + 0.3 * (hi - lo) / 8:g},0) node[right] {{$x$}};",
           rf"  \draw[->, thick] (0,{lo:g}) -- (0,{hi + 0.3 * (hi - lo) / 8:g}) node[above] {{$y$}};"]
    if spec["kind"] == "polygon":
        path = " -- ".join(f"({x:g},{y:g})" for x, y in spec["pts"]) + " -- cycle"
    else:
        R, d = spec["R"], spec["deg"]
        path = rf"(0,0) -- ({R:g},0) arc (0:{d}:{R:g}) -- cycle"
    out.append(rf"  \fill[blue!8] {path};")
    out.append(rf"  \draw[very thick] {path};")
    for (p, q) in _edges(spec):
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        d = (q[0] - p[0], q[1] - p[1])
        L = math.hypot(*d) or 1
        e = 0.18 * (hi - lo) / 8 if spec["kind"] == "polygon" else 0.06 * spec["R"]
        a = (m[0] - d[0] / L * e, m[1] - d[1] / L * e)
        b = (m[0] + d[0] / L * e, m[1] + d[1] / L * e)
        out.append(rf"  \draw[-latex, very thick, red] ({a[0]:.3f},{a[1]:.3f}) -- ({b[0]:.3f},{b[1]:.3f});")
    for (x, y), lab in zip(_corners(spec), spec["labels"]):
        pos = ("below" if y <= 0 else "above") + (" left" if x <= 0 else " right")
        out.append(rf"  \fill ({x:.3f},{y:.3f}) circle ({2 / sc:.2f}pt) node[{pos}] {{{_tikz_label(lab)}}};")
    if spec["kind"] == "sector":
        r0 = 0.3 * spec["R"]
        out.append(rf"  \draw ({r0:g},0) arc (0:{spec['deg']}:{r0:g});")
        mid = math.radians(spec["deg"] / 2)
        ang = ANG_TEX.get(spec["deg"], str(spec["deg"]) + r"^\circ")
        out.append(rf"  \node at ({(r0 + 0.12 * spec['R']) * math.cos(mid):.3f},{(r0 + 0.12 * spec['R']) * math.sin(mid):.3f}) "
                   rf"{{$\scriptstyle {ang}$}};")
    out += [r"\end{tikzpicture}", r"\end{center}"]
    return "\n".join(out)


# ============================================================
# 空間図形(斜投影の TikZ / plotly 3D)と楕円の光線
# ============================================================
# TikZ の3次元座標:x 軸は左下、y 軸は右、z 軸は上
TIKZ3D = r"x={(-0.55cm,-0.45cm)}, y={(1cm,0cm)}, z={(0cm,1cm)}"


def _axes3d(L, sc):
    return [rf"\begin{{tikzpicture}}[{TIKZ3D}, scale={sc:.3g}]",
            rf"  \draw[->, thick] (0,0,0) -- ({L[0]:g},0,0) node[below left] {{$x$}};",
            rf"  \draw[->, thick] (0,0,0) -- (0,{L[1]:g},0) node[right] {{$y$}};",
            rf"  \draw[->, thick] (0,0,0) -- (0,0,{L[2]:g}) node[above] {{$z$}};",
            r"  \node[below right] at (0,0,0) {$\mathrm{O}$};"]


def _p3(p):
    return "(" + ",".join(f"{float(v):.3f}" for v in p) + ")"


_TV_E, _TV_A = math.radians(28), math.radians(22)     # トーラスを見る向き(仰角・方位)
_TV_D = np.array([math.cos(_TV_E) * math.cos(_TV_A), math.cos(_TV_E) * math.sin(_TV_A), math.sin(_TV_E)])   # 視点の方向
_TV_X = np.array([-math.sin(_TV_A), math.cos(_TV_A), 0.0])
_TV_Y = np.cross(_TV_D, _TV_X)


def _torus_proj(p):
    """正射影:画面の (横, 縦)。p は (3,) または (3, n)"""
    return np.array([_TV_X @ p, _TV_Y @ p])


def _torus_lines(R, r, nu=121):
    """輪郭線(外側・内側)と断面の円(u = ±π/2)を, 見える部分と隠れる部分に分けた折れ線 [(点列, TikZ の線の指定)]"""
    ts = np.linspace(0.02 * r, 2.4 * (R + r), 500)

    def hidden(P):
        """点から視点の方向へ伸ばした半直線が, トーラスの内部を通れば隠れている"""
        Q = P[:, None, :] + _TV_D[:, None, None] * ts[None, :, None]          # (3, 点の数のための軸, 点)
        f = (np.hypot(Q[0], Q[1]) - R) ** 2 + Q[2] ** 2 - r * r
        return np.any(f < -1e-4 * r * r, axis=0)

    u = np.linspace(0, 2 * np.pi, nu)
    curves = []
    a = _TV_D[0] * np.cos(u) + _TV_D[1] * np.sin(u)
    for shift in (0.0, np.pi):                      # n·d = 0 となる v:輪郭線
        v = np.arctan2(-a, _TV_D[2]) + shift
        curves.append((np.array([(R + r * np.cos(v)) * np.cos(u), (R + r * np.cos(v)) * np.sin(u), r * np.sin(v)]), "very thick"))
    t = np.linspace(0, 2 * np.pi, 73)
    for sgn in (1, -1):                             # y 軸上の断面の円
        curves.append((np.array([0 * t, sgn * (R + r * np.cos(t)), r * np.sin(t)]), "thick, red"))
    out = []
    for P, style in curves:
        hid = hidden(P)
        XY = _torus_proj(P).T
        start = 0
        for i in range(1, len(hid) + 1):
            if i == len(hid) or hid[i] != hid[start]:
                seg = XY[start:i + 1] if i < len(hid) else XY[start:i]
                if len(seg) > 1:
                    out.append((seg, style + (", dashed" if hid[start] else "")))
                start = i
    return out


def _tikz_surface(spec):
    """円柱面・円錐面・トーラス面の見取り図(球と同じ描き方:z 軸が上, y 軸が右, x 軸が左下)"""
    k = spec["kind"]
    out = []
    if k == "cylinder3d":
        a, h = spec["a"], spec["h"]
        sc = 2.6 / max(a, h)
        e = 0.32 * a
        out += [rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
                rf"  \fill[blue!10] ({-a},0) arc (180:360:{a} and {e:.3f}) -- ({a},{h}) arc (0:180:{a} and {e:.3f}) -- cycle;",
                rf"  \draw[thick, dashed] ({a},0) arc (0:180:{a} and {e:.3f});",
                rf"  \draw[very thick] ({-a},0) arc (180:360:{a} and {e:.3f});",
                rf"  \draw[very thick] (0,{h}) ellipse ({a} and {e:.3f});",
                rf"  \draw[very thick] ({-a},0) -- ({-a},{h});  \draw[very thick] ({a},0) -- ({a},{h});",
                rf"  \draw[->, thick] (0,0) -- ({1.6 * a:.2f},0) node[right] {{$y$}};",
                rf"  \draw[->, thick] (0,0) -- (0,{h + 0.6 * max(a, h):.2f}) node[above] {{$z$}};",
                rf"  \draw[->, thick] (0,0) -- ({-0.75 * a:.2f},{-0.75 * a:.2f}) node[below left] {{$x$}};",
                rf"  \node[below right] at ({a},0) {{${a}$}};",
                rf"  \node[right] at ({a},{h}) {{$z={h}$}};"]
    elif k == "cone3d":
        h = spec["h"]
        sc = 2.4 / h
        e = 0.32 * h
        t0 = math.degrees(math.asin(e / h))          # 頂点から上の円に引いた接線の接点
        xt, yt = h * math.cos(math.radians(t0)), h - e * e / h
        out += [rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
                rf"  \fill[blue!10] (0,0) -- ({xt:.3f},{yt:.3f}) arc ({-t0:.2f}:{-180 + t0:.2f}:{h} and {e:.3f}) -- cycle;",
                rf"  \draw[very thick] (0,{h}) ellipse ({h} and {e:.3f});",
                rf"  \draw[very thick] ({-xt:.3f},{yt:.3f}) -- (0,0) -- ({xt:.3f},{yt:.3f});",
                rf"  \draw[thick, dashed] (0,{h}) -- ({h},{h}) node[midway, above] {{${h}$}};",
                rf"  \draw[->, thick] (0,0) -- ({1.6 * h:.2f},0) node[right] {{$y$}};",
                rf"  \draw[->, thick] (0,0) -- (0,{1.6 * h:.2f}) node[above] {{$z$}};",
                rf"  \draw[->, thick] (0,0) -- ({-0.6 * h:.2f},{-0.6 * h:.2f}) node[below left] {{$x$}};",
                rf"  \node[right] at ({h},{h}) {{$z={h}$}};",
                r"  \node[below right] at (0,0) {$\mathrm{O}$};"]
    else:   # トーラス:斜め上から見た正射影。輪郭線と y 軸上の断面の円, 隠れる部分は破線
        R, r = spec["R"], spec["r"]
        sc = 2.4 / (R + r)
        out += [rf"\begin{{tikzpicture}}[scale={sc:.3g}]"]
        for vis, line in _torus_lines(R, r):
            out.append(rf"  \draw[{line}] " + " -- ".join(f"({x:.3f},{y:.3f})" for x, y in vis) + ";")
        P = lambda p: _torus_proj(np.array(p, float))  # noqa: E731
        o, c, top = P((0, 0, 0)), P((0, R, 0)), P((0, R, r))
        yx, zx, xx = P((0, R + r + 0.9, 0)), P((0, 0, r + 1.2)), P((R + r + 0.6, 0, 0))
        out += [rf"  \draw[->, thick] ({o[0]:.3f},{o[1]:.3f}) -- ({yx[0]:.3f},{yx[1]:.3f}) node[right] {{$y$}};",
                rf"  \draw[->, thick] ({o[0]:.3f},{o[1]:.3f}) -- ({zx[0]:.3f},{zx[1]:.3f}) node[above] {{$z$}};",
                rf"  \draw[->, thick, densely dotted] ({o[0]:.3f},{o[1]:.3f}) -- ({xx[0]:.3f},{xx[1]:.3f}) node[below left] {{$x$}};",
                rf"  \draw[thick, blue] ({o[0]:.3f},{o[1]:.3f}) -- ({c[0]:.3f},{c[1]:.3f}) node[midway, below] {{${R}$}};",
                rf"  \draw[thick, red] ({c[0]:.3f},{c[1]:.3f}) -- ({top[0]:.3f},{top[1]:.3f}) node[midway, right] {{${r}$}};",
                r"  \node[below left] at (0,0) {$\mathrm{O}$};"]
    out.append(r"\end{tikzpicture}")
    return out


def _axis_frame(ax):
    """座標軸 ax を法線とする正規直交系 (n, e1, e2)(e1 × e2 = n。e1 → e2 の向きが n の正の側から見て反時計回り)"""
    k = "xyz".index(ax)
    E = np.eye(3)
    return E[k], E[(k + 1) % 3], E[(k + 2) % 3]


def _hull(P):
    P = sorted(set(P))
    if len(P) < 3:
        return P
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _runs(flags):
    """True が続く区間(添字のリスト)に分ける(周期的につなぐ)"""
    n = len(flags)
    if all(flags):
        return [list(range(n)) + [0]]
    start = next(i for i in range(n) if not flags[i])
    out, cur = [], []
    for j in range(1, n + 1):
        i = (start + j) % n
        if flags[i]:
            cur.append(i)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _sv_view(ax):
    """縁のある座標平面が斜めに見える向き(x 軸:方位 40°,y 軸:方位 55°,仰角 25°)。半球のふくらみも横から見える"""
    e, az = math.radians(25), math.radians(40 if ax == "x" else 55)
    D = np.array([math.cos(e) * math.cos(az), math.cos(e) * math.sin(az), math.sin(e)])
    X = np.array([-math.sin(az), math.cos(az), 0.0])
    return D, X, np.cross(D, X)


def _sphere_piece_tikz(spec):
    """縁が yz 平面・zx 平面にある半球面・円板(正射影で描く。縁のある座標平面を薄く描き,手前の縁は実線,奥は破線)"""
    R, k = spec["R"], spec["kind"]
    _TV_D, _TV_X, _TV_Y = _sv_view(spec["axis"])  # noqa: N806
    n, e1, e2 = _axis_frame(spec["axis"])
    pr = lambda q: (float(q @ _TV_X), float(q @ _TV_Y))  # noqa: E731
    c2 = lambda q: "({:.3f},{:.3f})".format(*pr(q))  # noqa: E731
    sc = 1.5 / R
    out = [rf"\begin{{tikzpicture}}[scale={sc:.3g}]"]
    L = 1.45 * R
    sq = [L * (sx * e1 + sy * e2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    out.append(r"  \fill[gray!18, opacity=0.6] " + " -- ".join(c2(q) for q in sq) + " -- cycle;")
    out.append(r"  \draw[gray!60] " + " -- ".join(c2(q) for q in sq) + " -- cycle;")
    pl = {"x": r"yz", "y": r"zx"}[spec["axis"]]
    out.append(rf"  \node[gray!70!black, anchor=south east, inner sep=1pt] at {c2(sq[2])} {{\scriptsize ${pl}$ 平面}};")
    for i, nm, pos in ((0, "x", "below left"), (1, "y", "right"), (2, "z", "above")):
        out.append(rf"  \draw[->, thick] (0,0) -- {c2(np.eye(3)[i] * 1.6 * R)} node[{pos}] {{${nm}$}};")
    T = np.linspace(0, 2 * np.pi, 145)[:-1]
    circ = [R * (math.cos(t) * e1 + math.sin(t) * e2) for t in T]
    if k == "hemisphere3d":
        pts = [pr(R * (math.sin(a) * math.cos(b) * e1 + math.sin(a) * math.sin(b) * e2 + math.cos(a) * n))
               for a in np.linspace(0, np.pi / 2, 19) for b in np.linspace(0, 2 * np.pi, 49)]
        hull = _hull([(round(x, 4), round(y, 4)) for x, y in pts])
        out.append(r"  \fill[blue!10, opacity=0.8] " + " -- ".join(f"({x:.3f},{y:.3f})" for x, y in hull) + " -- cycle;")
        sil = [R * (math.cos(t) * _TV_X + math.sin(t) * _TV_Y) for t in T]
        for run in _runs([q @ n >= -1e-9 for q in sil]):
            out.append(r"  \draw[very thick] " + " -- ".join(c2(sil[i]) for i in run) + ";")
        vis = [q @ _TV_D >= 0 for q in circ]
        for run in _runs(vis):
            out.append(r"  \draw[thick] " + " -- ".join(c2(circ[i]) for i in run) + ";")
        for run in _runs([not v for v in vis]):
            out.append(r"  \draw[thick, dashed] " + " -- ".join(c2(circ[i]) for i in run) + ";")
    else:
        poly = " -- ".join(c2(q) for q in circ) + " -- cycle"
        out.append(rf"  \fill[blue!12] {poly};")
        out.append(rf"  \draw[very thick] {poly};")
    if spec.get("orient"):
        t0 = max(T, key=lambda t: (R * (math.cos(t) * e1 + math.sin(t) * e2)) @ _TV_D)
        arc = [R * (math.cos(t) * e1 + math.sin(t) * e2) for t in np.linspace(t0 - 0.3, t0 + 0.3, 9)]
        out.append(r"  \draw[-latex, very thick, red] " + " -- ".join(c2(q) for q in arc) + ";")
        lab = 1.18 * R * (math.cos(t0) * e1 + math.sin(t0) * e2)
        out.append(rf"  \node at {c2(lab)} {{$C$}};")
    # 半径:中心から縁の奥側の点へ細い線を引いて値を書く(C の記号と重ならないように)
    tr = min(T, key=lambda t: (R * (math.cos(t) * e1 + math.sin(t) * e2)) @ _TV_D)
    qr = R * (math.cos(tr) * e1 + math.sin(tr) * e2)
    out.append(rf"  \draw[thin] (0,0) -- {c2(qr)} node[pos=0.6, above, inner sep=1pt] {{\small ${R}$}};")
    out.append(r"\end{tikzpicture}")
    return out


def _orient_xyz(X, Y, Z, ax):
    """縁が xy 平面にある図 (X, Y, Z) を,縁が ax 軸に垂直な平面にある図に移す(巡回置換)"""
    if ax == "x":
        return Z, X, Y
    if ax == "y":
        return Y, Z, X
    return X, Y, Z


def tikz3d(spec):
    k = spec["kind"]
    out = []
    if k == "segment3d":
        A, B = spec["A"], spec["B"]
        m = max(max(abs(v) for v in A + B), 1)
        L = [m + 1.5] * 3
        sc = 3.2 / (m + 1.5)
        out += _axes3d(L, sc)
        for P, lab in ((A, spec["labels"][0]), (B, spec["labels"][1])):
            out.append(rf"  \draw[dashed, gray] {_p3(P)} -- {_p3((P[0], P[1], 0))} -- {_p3((P[0], 0, 0))};")
            out.append(rf"  \draw[dashed, gray] {_p3((P[0], P[1], 0))} -- {_p3((0, P[1], 0))};")
        out.append(rf"  \draw[-latex, very thick, red] {_p3(A)} -- {_p3(B)};")
        for P, lab, pos in ((A, spec["labels"][0], "left"), (B, spec["labels"][1], "above right")):
            out.append(rf"  \fill {_p3(P)} circle ({2 / sc:.2f}pt) node[{pos}] {{{lab}}};")
    elif k == "plane_tri3d":
        a, b, c = spec["abc"]
        sc = 2.6 / max(a, b, c)
        out += _axes3d([a * 1.35, b * 1.35, c * 1.35], sc)
        out.append(rf"  \fill[blue!12] ({a},0,0) -- (0,{b},0) -- (0,0,{c}) -- cycle;")
        out.append(rf"  \draw[very thick] ({a},0,0) -- (0,{b},0) -- (0,0,{c}) -- cycle;")
        out.append(rf"  \draw[dashed] (0,0,0) -- ({a},0,0) -- (0,{b},0) -- cycle;")
        out.append(rf"  \node[left] at ({a},0,0) {{${a}$}};  \node[below] at (0,{b},0) {{${b}$}};  \node[left] at (0,0,{c}) {{${c}$}};")
        if spec.get("normal"):
            g = (a + b + c) / 3
            ctr = (a / 3, b / 3, c / 3)
            n = (c / a, c / b, 1)
            s = 0.7 * max(a, b, c) / math.sqrt(sum(x * x for x in n))
            out.append(rf"  \draw[-latex, very thick, red] {_p3(ctr)} -- {_p3(tuple(ctr[i] + s * n[i] for i in range(3)))} "
                       r"node[above right] {$\vec n$};")
            del g
    elif k == "box3d":
        a, b, c = spec["abc"]
        sc = 2.4 / max(a, b, c)
        out += _axes3d([a * 1.4, b * 1.3, c * 1.4], sc)
        V = lambda x, y, z: f"({x},{y},{z})"  # noqa: E731
        out.append(rf"  \fill[blue!8] {V(a,0,0)} -- {V(a,b,0)} -- {V(a,b,c)} -- {V(a,0,c)} -- cycle;")
        out.append(rf"  \fill[blue!14] {V(0,0,c)} -- {V(a,0,c)} -- {V(a,b,c)} -- {V(0,b,c)} -- cycle;")
        out.append(rf"  \draw[very thick] {V(a,0,0)} -- {V(a,b,0)} -- {V(a,b,c)} -- {V(a,0,c)} -- cycle;")
        out.append(rf"  \draw[very thick] {V(a,0,c)} -- {V(0,0,c)} -- {V(0,b,c)} -- {V(a,b,c)};")
        out.append(rf"  \draw[very thick] {V(a,b,0)} -- {V(0,b,0)} -- {V(0,b,c)};")
        out.append(rf"  \draw[dashed] {V(0,0,0)} -- {V(a,0,0)};  \draw[dashed] {V(0,0,0)} -- {V(0,b,0)};  \draw[dashed] {V(0,0,0)} -- {V(0,0,c)};")
        out.append(rf"  \node[left] at ({a},0,0) {{${a}$}};  \node[below] at (0,{b},0) {{${b}$}};  \node[left] at (0,0,{c}) {{${c}$}};")
    elif k in ("cylinder3d", "cone3d", "torus3d"):
        return out + _tikz_surface(spec)
    elif k in ("hemisphere3d", "disk3d") and spec.get("axis", "z") != "z":
        return out + _sphere_piece_tikz(spec)
    elif k in ("sphere3d", "hemisphere3d", "disk3d"):
        # 球・半球・円板は、教科書によくある見取り図(輪郭の円 + 赤道の楕円)で描く
        R = spec["R"]
        sc = 1.5 / R
        e = 0.32 * R
        out += [rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
                rf"  \draw[->, thick] (0,0) -- ({1.6 * R:.2f},0) node[right] {{$y$}};",
                rf"  \draw[->, thick] (0,0) -- (0,{1.6 * R:.2f}) node[above] {{$z$}};",
                rf"  \draw[->, thick] (0,0) -- ({-0.75 * R:.2f},{-0.75 * R:.2f}) node[below left] {{$x$}};"]
        if k == "disk3d":
            out.append(rf"  \fill[blue!12] (0,0) ellipse ({R} and {e:.3f});")
            out.append(rf"  \draw[very thick] (0,0) ellipse ({R} and {e:.3f});")
        else:
            if k == "sphere3d":
                out.append(rf"  \fill[blue!10, opacity=0.8] (0,0) circle ({R});")
                out.append(rf"  \draw[very thick] (0,0) circle ({R});")
            else:
                out.append(rf"  \fill[blue!10, opacity=0.8] ({-R},0) arc (180:0:{R}) arc (0:-180:{R} and {e:.3f});")
                out.append(rf"  \draw[very thick] ({-R},0) arc (180:0:{R});")
            out.append(rf"  \draw[thick, dashed] ({R},0) arc (0:180:{R} and {e:.3f});")
            out.append(rf"  \draw[thick] ({-R},0) arc (180:360:{R} and {e:.3f});")
        if spec.get("orient"):
            out.append(rf"  \draw[-latex, very thick, red] ({-0.25 * R:.3f},{-e * 0.968:.3f}) -- ({0.25 * R:.3f},{-e * 0.968:.3f});")
            out.append(rf"  \node[below] at (0,{-e:.3f}) {{$C$}};")
        out.append(rf"  \node[below right] at ({R},0) {{${R}$}};")
        out.append(r"\end{tikzpicture}")
        return out
    out.append(r"\end{tikzpicture}")
    return out


def _ellipse_geom(spec):
    """図の仕様から (a, b, 回転角, F1, F2, x の広がり, y の広がり, 法線の向き)。古い仕様(焦点が x 軸上)にも対応"""
    a, b = spec["ab"]
    th = spec.get("theta", 0.0)
    Q = spec["Q"]
    n0 = (2 * Q[0] / a ** 2, 2 * Q[1] / b ** 2)   # x²/a² + y²/b² = 1(回転なし)の法線
    if a < b and not th:                      # 古い仕様で縦長:焦点は y 軸上
        a, b, th = b, a, math.pi / 2
    c = math.sqrt(a * a - b * b)
    F1, F2 = spec.get("foci", ((-c * math.cos(th), -c * math.sin(th)), (c * math.cos(th), c * math.sin(th))))
    ex = math.hypot(a * math.cos(th), b * math.sin(th))
    ey = math.hypot(a * math.sin(th), b * math.cos(th))
    n = spec.get("nvec", n0)
    return a, b, th, F1, F2, ex, ey, n


def tikz_ellipse(spec):
    a, b, th, F1, F2, ex, ey, n = _ellipse_geom(spec)
    sc = 5.5 / (2 * max(ex, ey))
    rot = f", rotate={math.degrees(th):g}" if th else ""
    out = [rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
           rf"  \draw[->, thick] ({-ex * 1.2:.2f},0) -- ({ex * 1.25:.2f},0) node[right] {{$x$}};",
           rf"  \draw[->, thick] (0,{-ey * 1.25:.2f}) -- (0,{ey * 1.3:.2f}) node[above] {{$y$}};",
           rf"  \draw[very thick{rot}] (0,0) ellipse ({a:.4g} and {b:.4g});",
           rf"  \fill ({F1[0]:g},{F1[1]:g}) circle ({2 / sc:.2f}pt) node[below left] {{$\mathrm{{F}}_1$}};",
           rf"  \fill ({F2[0]:g},{F2[1]:g}) circle ({2 / sc:.2f}pt) node[below right] {{$\mathrm{{F}}_2$}};"]
    for p, q in spec.get("rays", []):
        out.append(rf"  \draw[-latex, very thick, red] ({p[0]:.3f},{p[1]:.3f}) -- ({q[0]:.3f},{q[1]:.3f});")
    Q = spec["Q"]
    out.append(rf"  \fill ({Q[0]:.3f},{Q[1]:.3f}) circle ({2 / sc:.2f}pt) node[{'above' if Q[1] >= 0 else 'below'} "
               rf"{'right' if Q[0] >= 0 else 'left'}] {{$\mathrm{{Q}}$}};")
    if spec.get("normal"):
        L = math.hypot(*n)
        s = 0.35 * max(ex, ey) / L
        out.append(rf"  \draw[-latex, thick, blue] ({Q[0]:.3f},{Q[1]:.3f}) -- ({Q[0] - s * n[0]:.3f},{Q[1] - s * n[1]:.3f}) "
                   r"node[left] {$-\nabla g$};")
    out.append(r"\end{tikzpicture}")
    return out


def _arrowhead(p, d, length, radius, color="#d62728", n=16):
    """点 p を中心に, 向き d の小さな円錐(矢じり)を Mesh3d で描く。大きさはデータの単位で指定する
    (go.Cone は画面上の大きさの調整が難しいので使わない)"""
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(d, a)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    base = p - d * length / 2
    ring = base + radius * (np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2))
    pts = np.vstack([ring, p + d * length / 2, base])      # n: 先端, n+1: 底の中心
    i = list(range(n)) * 2
    j = [(m + 1) % n for m in range(n)] * 2
    k = [n] * n + [n + 1] * n
    return go.Mesh3d(x=pts[:, 0], y=pts[:, 1], z=pts[:, 2], i=i, j=j, k=k, color=color, opacity=1.0,
                     flatshading=True, hoverinfo="skip")


def plotly3d(spec, height=420):
    k = spec["kind"]
    fig = go.Figure()
    if k == "segment3d":
        A, B = spec["A"], spec["B"]
        fig.add_trace(go.Scatter3d(x=[A[0], B[0]], y=[A[1], B[1]], z=[A[2], B[2]], mode="lines+markers+text",
                                   text=spec.get("web_labels", ["始点", "終点"]),
                                   line=dict(color="#d62728", width=7), marker=dict(size=5, color="black")))
        fig.add_trace(go.Cone(x=[B[0]], y=[B[1]], z=[B[2]], u=[B[0] - A[0]], v=[B[1] - A[1]], w=[B[2] - A[2]],
                              sizemode="absolute", sizeref=0.6, anchor="tip", showscale=False,
                              colorscale=[[0, "#d62728"], [1, "#d62728"]]))
    elif k == "plane_tri3d":
        a, b, c = spec["abc"]
        fig.add_trace(go.Mesh3d(x=[a, 0, 0], y=[0, b, 0], z=[0, 0, c], i=[0], j=[1], k=[2], color="#1f77b4", opacity=0.45))
        fig.add_trace(go.Scatter3d(x=[a, 0, 0, a], y=[0, b, 0, 0], z=[0, 0, c, 0], mode="lines", line=dict(color="black", width=5)))
    elif k == "box3d":
        a, b, c = spec["abc"]
        E = [((0, 0, 0), (a, 0, 0)), ((0, 0, 0), (0, b, 0)), ((0, 0, 0), (0, 0, c)), ((a, 0, 0), (a, b, 0)), ((a, 0, 0), (a, 0, c)),
             ((0, b, 0), (a, b, 0)), ((0, b, 0), (0, b, c)), ((0, 0, c), (a, 0, c)), ((0, 0, c), (0, b, c)),
             ((a, b, 0), (a, b, c)), ((a, 0, c), (a, b, c)), ((0, b, c), (a, b, c))]
        for p, q in E:
            fig.add_trace(go.Scatter3d(x=[p[0], q[0]], y=[p[1], q[1]], z=[p[2], q[2]], mode="lines", line=dict(color="black", width=5)))
    elif k == "cylinder3d":
        a, h = spec["a"], spec["h"]
        t, z = np.meshgrid(np.linspace(0, 2 * np.pi, 60), np.linspace(0, h, 12))
        fig.add_trace(go.Surface(x=a * np.cos(t), y=a * np.sin(t), z=z, opacity=0.45, showscale=False, colorscale="Blues"))
        tt = np.linspace(0, 2 * np.pi, 120)
        for zz in (0, h):
            fig.add_trace(go.Scatter3d(x=a * np.cos(tt), y=a * np.sin(tt), z=0 * tt + zz, mode="lines", line=dict(color="#d62728", width=6)))
    elif k == "cone3d":
        h = spec["h"]
        rr, t = np.meshgrid(np.linspace(0, h, 12), np.linspace(0, 2 * np.pi, 60))
        fig.add_trace(go.Surface(x=rr * np.cos(t), y=rr * np.sin(t), z=rr, opacity=0.45, showscale=False, colorscale="Blues"))
        tt = np.linspace(0, 2 * np.pi, 120)
        fig.add_trace(go.Scatter3d(x=h * np.cos(tt), y=h * np.sin(tt), z=0 * tt + h, mode="lines", line=dict(color="#d62728", width=6)))
    elif k == "torus3d":
        R, r = spec["R"], spec["r"]
        u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 60), np.linspace(0, 2 * np.pi, 30))
        fig.add_trace(go.Surface(x=(R + r * np.cos(v)) * np.cos(u), y=(R + r * np.cos(v)) * np.sin(u), z=r * np.sin(v),
                                 opacity=0.5, showscale=False, colorscale="Blues"))
        tt = np.linspace(0, 2 * np.pi, 120)
        fig.add_trace(go.Scatter3d(x=R + r * np.cos(tt), y=0 * tt, z=r * np.sin(tt), mode="lines", line=dict(color="#d62728", width=6)))
    else:
        R = spec["R"]
        ax = spec.get("axis", "z")
        if k == "disk3d":
            r, t = np.meshgrid(np.linspace(0, R, 10), np.linspace(0, 2 * np.pi, 60))
            X, Y, Z = _orient_xyz(r * np.cos(t), r * np.sin(t), 0 * r, ax)
            fig.add_trace(go.Surface(x=X, y=Y, z=Z, opacity=0.5, showscale=False, colorscale="Blues"))
        else:
            u, v = np.meshgrid(np.linspace(0, np.pi / 2 if k == "hemisphere3d" else np.pi, 30), np.linspace(0, 2 * np.pi, 60))
            X, Y, Z = _orient_xyz(R * np.sin(u) * np.cos(v), R * np.sin(u) * np.sin(v), R * np.cos(u), ax)
            fig.add_trace(go.Surface(x=X, y=Y, z=Z, opacity=0.45, showscale=False, colorscale="Blues"))
        t = np.linspace(0, 2 * np.pi, 120)
        X, Y, Z = _orient_xyz(R * np.cos(t), R * np.sin(t), 0 * t, ax)
        fig.add_trace(go.Scatter3d(x=X, y=Y, z=Z, mode="lines", line=dict(color="#d62728", width=6)))
        if spec.get("orient"):   # 向き:縁の上の矢印(コーン)
            tt = np.array([0.0, 2 * np.pi / 3, 4 * np.pi / 3])
            X, Y, Z = _orient_xyz(R * np.cos(tt), R * np.sin(tt), 0 * tt, ax)
            U, V, W = _orient_xyz(-np.sin(tt), np.cos(tt), 0 * tt, ax)
            for p, d in zip(np.stack([X, Y, Z], 1), np.stack([U, V, W], 1)):
                fig.add_trace(_arrowhead(p, d, 0.22 * R, 0.08 * R))
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), scene=dict(aspectmode="data"), showlegend=False)
    return fig


def plotly_ellipse(spec, height=380):
    a, b, th, F1, F2, ex, ey, n = _ellipse_geom(spec)
    t = np.linspace(0, 2 * np.pi, 300)
    X, Y = a * np.cos(t), b * np.sin(t)
    fig = go.Figure(go.Scatter(x=math.cos(th) * X - math.sin(th) * Y, y=math.sin(th) * X + math.cos(th) * Y,
                               mode="lines", line=dict(color="black", width=3)))
    for p, q in spec.get("rays", []):
        fig.add_annotation(x=q[0], y=q[1], ax=p[0], ay=p[1], xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                           arrowhead=3, arrowsize=1.5, arrowwidth=2.5, arrowcolor="#d62728", text="")
    Q = spec["Q"]
    fig.add_trace(go.Scatter(x=[F1[0], F2[0], Q[0]], y=[F1[1], F2[1], Q[1]], mode="markers+text", text=["F₁", "F₂", "Q"],
                             textposition="bottom center", marker=dict(size=9, color="black")))
    if spec.get("normal"):
        nv = np.array(n, float)
        nv = nv / np.linalg.norm(nv) * 0.35 * max(ex, ey)
        fig.add_annotation(x=Q[0] - nv[0], y=Q[1] - nv[1], ax=Q[0], ay=Q[1], xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=3, arrowwidth=2, arrowcolor="#1f77b4", text="")
    layout(fig, height=height, equal=True, xlab="x", ylab="y", legend=False,
           xrange=(-1.2 * ex, 1.2 * ex), yrange=(-1.3 * ey, 1.3 * ey))
    return fig


_plotly2d = plotly_fig
_tikz2d = tikz


# ============================================================
# 平面曲線をつないだ道(円・円弧・線分。各部分に向きの矢印と名前)
#   {"kind": "path2d", "pieces": [{"pts": [[x..], [y..]], "label": "C_1"}, ...],
#    "points": [(x, y, "A"), ...], "fill": True}
# ============================================================
PIECE_COLORS = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e"]
PIECE_TIKZ = ["red", "blue", "green!60!black", "orange"]


def _path_extent(spec):
    xs = [v for pc in spec["pieces"] for v in pc["pts"][0]] + [p[0] for p in spec.get("points", [])]
    ys = [v for pc in spec["pieces"] for v in pc["pts"][1]] + [p[1] for p in spec.get("points", [])]
    lo = math.floor(min(min(xs), min(ys), 0)) - 1
    hi = math.ceil(max(max(xs), max(ys), 0)) + 1
    return lo, hi


def _mid_arrow(pc):
    x, y = pc["pts"]
    k = len(x) // 2
    k0, k1 = max(k - 2, 0), min(k + 2, len(x) - 1)
    return (x[k0], y[k0]), (x[k1], y[k1]), (x[k], y[k])


def plotly_path2d(spec, height=380):
    fig = go.Figure()
    if spec.get("fill"):
        X = [v for pc in spec["pieces"] for v in pc["pts"][0]]
        Y = [v for pc in spec["pieces"] for v in pc["pts"][1]]
        fig.add_trace(go.Scatter(x=X, y=Y, mode="lines", fill="toself", fillcolor="rgba(31,119,180,0.12)",
                                 line=dict(width=0), hoverinfo="skip", showlegend=False))
    lo, hi = _path_extent(spec)
    for i, pc in enumerate(spec["pieces"]):
        col = PIECE_COLORS[i % 4]
        x, y = pc["pts"]
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color=col, width=3.5), name=pc.get("label", "C"),
                                 hoverinfo="skip"))
        a, b, m = _mid_arrow(pc)
        fig.add_annotation(x=b[0], y=b[1], ax=a[0], ay=a[1], xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                           arrowhead=3, arrowsize=1.8, arrowwidth=2.5, arrowcolor=col, text="")
        if pc.get("label"):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            off = 0.06 * (hi - lo)
            fig.add_annotation(x=m[0] - dy / L * off, y=m[1] + dx / L * off, text=_html(pc["label"]), showarrow=False,
                               font=dict(size=17, color=col))
    for (x, y, lab) in spec.get("points", []):
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers", marker=dict(color="black", size=8), hoverinfo="skip",
                                 showlegend=False))
        fig.add_annotation(x=x, y=y, text=_html(lab), showarrow=False, xshift=-14 if x <= 0 else 14,
                           yshift=-14 if y <= 0 else 14, font=dict(size=17))
    fig.update_xaxes(dtick=1, zeroline=True, zerolinecolor="black", zerolinewidth=2, showgrid=True)
    fig.update_yaxes(dtick=1, zeroline=True, zerolinecolor="black", zerolinewidth=2, showgrid=True)
    layout(fig, height=height, equal=True, xlab="x", ylab="y", xrange=(lo, hi), yrange=(lo, hi), legend=False)
    return fig


def tikz_path2d(spec):
    lo, hi = _path_extent(spec)
    sc = min(0.7, 5.0 / (hi - lo))
    out = [rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
           rf"  \draw[step=1, gray!35, very thin] ({lo},{lo}) grid ({hi},{hi});",
           rf"  \draw[->, thick] ({lo},0) -- ({hi + 0.4},0) node[right] {{$x$}};",
           rf"  \draw[->, thick] (0,{lo}) -- (0,{hi + 0.4}) node[above] {{$y$}};"]
    if spec.get("fill"):
        X = [v for pc in spec["pieces"] for v in pc["pts"][0]]
        Y = [v for pc in spec["pieces"] for v in pc["pts"][1]]
        out.append(r"  \fill[blue!8] plot coordinates {" + " ".join(f"({a:.3f},{b:.3f})" for a, b in zip(X, Y)) + "} -- cycle;")
    for i, pc in enumerate(spec["pieces"]):
        col = PIECE_TIKZ[i % 4]
        x, y = pc["pts"]
        step = max(1, len(x) // 40)
        pts = list(zip(x[::step], y[::step]))
        if (pts[-1][0], pts[-1][1]) != (x[-1], y[-1]):
            pts.append((x[-1], y[-1]))
        out.append(rf"  \draw[very thick, {col}] plot coordinates {{" + " ".join(f"({a:.3f},{b:.3f})" for a, b in pts) + "};")
        a, b, m = _mid_arrow(pc)
        out.append(rf"  \draw[-latex, very thick, {col}] ({a[0]:.3f},{a[1]:.3f}) -- ({b[0]:.3f},{b[1]:.3f});")
        if pc.get("label"):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            off = 0.07 * (hi - lo)
            out.append(rf"  \node[{col}] at ({m[0] - dy / L * off:.3f},{m[1] + dx / L * off:.3f}) {{{_tikz_label(pc['label'])}}};")
    for (x, y, lab) in spec.get("points", []):
        pos = ("below" if y <= 0 else "above") + (" left" if x <= 0 else " right")
        out.append(rf"  \fill ({x:.3f},{y:.3f}) circle ({2 / sc:.2f}pt) node[{pos}] {{{_tikz_label(lab)}}};")
    out.append(r"\end{tikzpicture}")
    return out


def arc_pts(cx, cy, R, t0, t1, n=81):
    t = np.linspace(t0, t1, n)
    return [list(map(float, cx + R * np.cos(t))), list(map(float, cy + R * np.sin(t)))]


def seg_pts(A, B, n=21):
    t = np.linspace(0, 1, n)
    return [list(map(float, A[0] + (B[0] - A[0]) * t)), list(map(float, A[1] + (B[1] - A[1]) * t))]


# ============================================================
# 周期関数のグラフ(フーリエ級数の演習)
#   {"kind": "fgraph", "pieces": [[[x..], [y..]], ...], "open": [(x, y)], "closed": [(x, y)],
#    "xt": [(x, "\\pi", "π")], "yt": [(y, "\\pi^2", "π²")], "mark": (x, y, "x_0") or None}
#   x は実際の値(π を含む)。LaTeX では x/π を 1 目盛りにして描く
# ============================================================
def plotly_fgraph(spec, height=320):
    fig = go.Figure()
    for x, y in spec["pieces"]:
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color="#1f77b4", width=3), hoverinfo="skip",
                                 showlegend=False))
    for key, fill in (("open", "white"), ("closed", "#1f77b4")):
        pts = spec.get(key, [])
        if pts:
            fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="markers", hoverinfo="skip",
                                     marker=dict(color=fill, size=9, line=dict(color="#1f77b4", width=2)), showlegend=False))
    if spec.get("mark"):
        x, y, lab = spec["mark"][:3]
        lab = spec["mark"][3] if len(spec["mark"]) > 3 else _html(lab)
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text", text=[lab], textposition="top right",
                                 marker=dict(color="#d62728", size=12), textfont=dict(size=16, color="#d62728"),
                                 hoverinfo="skip", showlegend=False))
    fig.update_xaxes(tickvals=[t[0] for t in spec["xt"]], ticktext=[t[2] for t in spec["xt"]], zeroline=True,
                     zerolinecolor="black", zerolinewidth=2)
    fig.update_yaxes(tickvals=[t[0] for t in spec["yt"]], ticktext=[t[2] for t in spec["yt"]], zeroline=True,
                     zerolinecolor="black", zerolinewidth=2)
    layout(fig, height=height, xlab="x", ylab="y", legend=False)
    return fig


def tikz_fgraph(spec):
    import math as _m
    ys = [v for _, y in spec["pieces"] for v in y] + [0.0]
    ymax = max(abs(v) for v in ys) or 1.0
    sy = 1.6 / ymax
    X = lambda x: x / _m.pi  # noqa: E731
    xs = [X(v) for x, _ in spec["pieces"] for v in x]
    lo, hi = min(xs), max(xs)
    ylo, yhi = min(min(ys) * sy, 0) - 0.4, max(max(ys) * sy, 0) + 0.4
    out = [r"\begin{tikzpicture}[scale=0.9]",
           rf"  \draw[->, thick] ({lo - 0.3:.2f},0) -- ({hi + 0.4:.2f},0) node[right] {{$x$}};",
           rf"  \draw[->, thick] (0,{ylo:.2f}) -- (0,{yhi:.2f}) node[above] {{$y$}};"]
    for v, t, _ in spec["xt"]:
        if abs(v) > 1e-12:
            out.append(rf"  \draw ({X(v):.3f},0.06) -- ({X(v):.3f},-0.06) node[below, font=\scriptsize] {{${t}$}};")
    for v, t, _ in spec["yt"]:
        if abs(v) > 1e-12:
            out.append(rf"  \draw[gray!60, dashed] ({lo:.2f},{v * sy:.3f}) -- ({hi:.2f},{v * sy:.3f});")
            out.append(rf"  \node[left, font=\scriptsize, fill=white, inner sep=1pt] at (0,{v * sy:.3f}) {{${t}$}};")
    for x, y in spec["pieces"]:
        step = max(1, len(x) // 30)
        pts = list(zip(x[::step], y[::step]))
        if pts[-1] != (x[-1], y[-1]):
            pts.append((x[-1], y[-1]))
        out.append(r"  \draw[very thick, blue] plot coordinates {" + " ".join(f"({X(a):.3f},{b * sy:.3f})" for a, b in pts) + "};")
    for x, y in spec.get("open", []):
        out.append(rf"  \draw[blue, thick, fill=white] ({X(x):.3f},{y * sy:.3f}) circle (1.6pt);")
    for x, y in spec.get("closed", []):
        out.append(rf"  \fill[blue] ({X(x):.3f},{y * sy:.3f}) circle (1.8pt);")
    if spec.get("mark"):
        x, y, lab = spec["mark"][:3]
        out.append(rf"  \fill[red] ({X(x):.3f},{y * sy:.3f}) circle (2.4pt) node[above right, red] {{${lab}$}};")
    out.append(r"\end{tikzpicture}")
    return out


def plotly_fig(spec, height=420):  # noqa: F811
    if spec is None:
        return None
    if spec["kind"] in ("segment3d", "plane_tri3d", "box3d", "sphere3d", "hemisphere3d", "disk3d", "cylinder3d", "cone3d", "torus3d"):
        return plotly3d(spec, height)
    if spec["kind"] == "ellipse":
        return plotly_ellipse(spec, height)
    if spec["kind"] == "path2d":
        return plotly_path2d(spec, height)
    if spec["kind"] == "fgraph":
        return plotly_fgraph(spec, min(height, 340))
    return _plotly2d(spec, height)


def tikz(spec):  # noqa: F811
    """図の TikZ。spec["complex"] が真なら、全体をコメントアウトして出す(必要なら % を外して使う)"""
    if spec is None:
        return ""
    if spec["kind"] in ("segment3d", "plane_tri3d", "box3d", "sphere3d", "hemisphere3d", "disk3d", "cylinder3d", "cone3d", "torus3d"):
        lines = [r"\begin{center}"] + tikz3d(spec) + [r"\end{center}"]
    elif spec["kind"] == "ellipse":
        lines = [r"\begin{center}"] + tikz_ellipse(spec) + [r"\end{center}"]
    elif spec["kind"] == "path2d":
        lines = [r"\begin{center}"] + tikz_path2d(spec) + [r"\end{center}"]
    elif spec["kind"] == "fgraph":
        lines = [r"\begin{center}"] + tikz_fgraph(spec) + [r"\end{center}"]
    else:
        code = _tikz2d(spec)
        if not code:
            return ""
        lines = code.split("\n")
    if spec.get("complex"):
        return "% 図が複雑なためコメントアウトしています(必要なら各行の % を外す)\n" + "\n".join("% " + s for s in lines)
    return "\n".join(lines)
