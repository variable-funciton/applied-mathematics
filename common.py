"""全分野で共通に使う描画・数値計算の部品"""
import math
import re

import numpy as np
import plotly.graph_objects as go
import streamlit as st

# 色(系列の区別用)
C1, C2, C3, C4 = "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e"
GRAY = "#888888"


def trapz(y, x=None, dx=1.0, axis=-1):
    """numpy のバージョン差(trapz / trapezoid)を吸収する台形公式"""
    f = getattr(np, "trapezoid", None) or np.trapz
    return f(y, x=x, dx=dx, axis=axis)


def layout(fig, title=None, height=420, equal=False, xlab=None, ylab=None,
           xrange=None, yrange=None, legend=True):
    fig.update_layout(
        title=title,
        height=height,
        margin=dict(l=45, r=15, t=55 if title else 25, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        showlegend=legend,
    )
    if xlab:
        fig.update_xaxes(title_text=xlab)
    if ylab:
        fig.update_yaxes(title_text=ylab)
    if xrange is not None:
        fig.update_xaxes(range=list(xrange))
    if yrange is not None:
        fig.update_yaxes(range=list(yrange))
    if equal:
        fig.update_yaxes(scaleanchor="x", scaleratio=1)
    return fig


# ------------------------------------------------------------
# スマートフォンでの表示
# ------------------------------------------------------------
PHONE_W = 305               # スマートフォンで, 図の題名の1行に使う幅(px)


def is_phone():
    """スマートフォンからの閲覧かどうか(ブラウザが送る User-Agent で判定。わからなければ False)"""
    try:
        ua = st.context.headers.get("User-Agent")
    except Exception:                       # 画面の外(テストなど)で呼ばれたとき
        return False
    return isinstance(ua, str) and "Mobi" in ua


def text_width(s, size):
    """文字列のおよその幅(px)。全角は size, 半角は 0.56 size とみなす"""
    return sum(1.0 if ord(c) > 0x2E7F else 0.56 for c in re.sub(r"<[^>]*>", "", s)) * size


def wrap_title(text, size=14, width=PHONE_W):
    """図の題名を width px ごとに折り返した行のリスト(<sub> などのタグがあるときは折り返さない)"""
    text = re.sub(r"</?b>", "", text)
    if re.search(r"<(i|su[bp])", text):
        return [text]
    lines = []
    for part in re.split(r"<br\s*/?>", text):
        cur = ""
        for ch in part:
            if cur and text_width(cur + ch, size) > width:
                lines.append(cur)
                cur = ch.strip()
            else:
                cur += ch
        lines.append(cur)
    return lines


def legend_rows(names, grouped, width=285):
    """横に並べた凡例のおよその行数。Plotly は, ふつうは列をそろえ, legendgroup があるときは左から順に詰めて並べる"""
    w = [text_width(n, 12) + 44 for n in names]
    if not grouped:
        return math.ceil(len(w) / max(1, int(width // max(w))))
    rows, x = 1, 0.0
    for v in w:
        if x and x + v > width:
            rows, x = rows + 1, 0.0
        x += v
    return rows


def phone_layout(traces, L, changing=False):
    """スマートフォン用に変えるレイアウトの項目を返す。
    上から「題名(折り返す) → 図 → 横軸の名前 → 再生のスライダー → ボタン → 凡例」の順に並べ, 重ならないようにする。
    traces:[(type, name, showlegend, legendgroup), ...], L:今のレイアウト(dict),
    changing:題名がコマごとに変わる図(行数が変わって図が上下に動かないよう, 余裕をみた行数を確保する)"""
    kinds = [t or "scatter" for t, *_ in traces]
    is3d = any(k in ("scatter3d", "surface", "cone", "mesh3d", "isosurface", "volume", "streamtube") for k in kinds)
    title = (L.get("title") or {}).get("text") or ""
    lines = wrap_title(title) if title else []
    nline = len(lines)
    if changing and lines:
        nline = max(nline, math.ceil(text_width(title, 14) * 1.2 / PHONE_W))
    names = [n for _, n, s, _ in traces if n and s is not False]
    legend = L.get("showlegend") is not False and len(names) > (0 if L.get("showlegend") else 1)
    rows = legend_rows(names, grouped=any(g for *_, g in traces)) if legend else 0
    h = L.get("height") or 450
    plot_h = min(max(h - 60, 240), 340) if is3d else min(max(h - 90, 170), 300)
    top = 14 + 19 * nline if nline else (6 if is3d else 22)
    xtitle = ((L.get("xaxis") or {}).get("title") or {}).get("text")
    below = 4 if is3d else (62 if xtitle else 38)          # 図の下端から, 次に置くものまでの距離
    out = {}
    if L.get("sliders"):
        out["sliders"] = [{**s, "x": 0, "len": 1, "y": 0, "yanchor": "top", "pad": {"t": below - 6}} for s in L["sliders"]]
        below += 78
    if L.get("updatemenus"):
        out["updatemenus"] = [{**u, "x": 0, "xanchor": "left", "y": 0, "yanchor": "top", "pad": {"t": below}}
                              for u in L["updatemenus"]]
        below += 46
    bottom = below + 19 * rows + 8
    left = (L.get("margin") or {}).get("l")
    out.update(height=plot_h + top + bottom,
               margin=dict(t=top, b=bottom, l=0 if is3d else min(45 if left is None else left, 45), r=0 if is3d else 12))
    if lines:
        out["title"] = dict(text="<br>".join(lines), font=dict(size=14), x=0, xref="container", xanchor="left",
                            y=1, yref="container", yanchor="top", pad=dict(t=8, l=4))
    if legend:
        out["legend"] = dict(orientation="h", x=0, xanchor="left", y=-below / plot_h, yanchor="top", font=dict(size=12))
    if not is3d and all(not k.startswith("scattergeo") for k in kinds):
        out["dragmode"] = False                            # 図の上で指を動かしても, ページをスクロールできる
    return out


NAMED = ("scatter", "bar", "scatter3d", "scatterpolar", "barpolar", "cone", "surface", "mesh3d")


def fit(fig, changing=False):
    """表示の直前の調整:名前のない系列を凡例から外し, スマートフォンなら配置を変える"""
    for t in fig.data:
        if not t.name and t.type in NAMED:                 # そのままだと, 空白や「trace 0」が凡例に出る
            t.showlegend = False
    if is_phone():
        fig.update_layout(**phone_layout([(t.type, t.name, t.showlegend, getattr(t, "legendgroup", None)) for t in fig.data],
                                         fig.layout.to_plotly_json(), changing))
    return fig


def show(fig, key=None):
    st.plotly_chart(fit(fig), width="stretch", key=key)


def fold(label):
    """PC では開いた状態, スマートフォンでは閉じた状態で始まる折りたたみ"""
    return st.expander(label, expanded=not is_phone())


def quiver(X, Y, U, V, length=0.25, normalize=True, color=C1, name="ベクトル場",
           width=1.4, head=0.35):
    """矢印の集まりを1本の Scatter(線)として返す。
    normalize=True なら向きだけ(長さを揃える)、False なら最大の長さが length になるよう縮尺。"""
    X, Y, U, V = (np.ravel(a).astype(float) for a in (X, Y, U, V))
    mag = np.hypot(U, V)
    ok = np.isfinite(mag) & (mag > 1e-12)
    X, Y, U, V, mag = X[ok], Y[ok], U[ok], V[ok], mag[ok]
    if normalize:
        U, V = U / mag * length, V / mag * length
    else:
        s = length / mag.max() if mag.size else 1.0
        U, V = U * s, V * s
    xs, ys = [], []
    for x, y, u, v in zip(X, Y, U, V):
        x1, y1 = x + u, y + v
        xs += [x, x1, None]
        ys += [y, y1, None]
        # 矢じり(±25°)
        L = np.hypot(u, v) * head
        ang = np.arctan2(v, u)
        for d in (np.pi - 0.45, np.pi + 0.45):
            xs += [x1, x1 + L * np.cos(ang + d), None]
            ys += [y1, y1 + L * np.sin(ang + d), None]
    return go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=width),
                      name=name, hoverinfo="skip")


def arrow(x0, y0, dx, dy, color=C2, name="", width=3):
    """1本の太い矢印"""
    return quiver([x0], [y0], [dx], [dy], length=1.0, normalize=False, color=color,
                  name=name, width=width, head=0.18) if np.hypot(dx, dy) > 1e-12 else \
        go.Scatter(x=[x0], y=[y0], mode="markers", marker=dict(color=color), name=name)


def animate(x, frames, names, labels, colors=None, dashes=None, static=(),
            title=None, xlab=None, ylab=None, yrange=None, height=430,
            duration=60, label_prefix="t = ", modes=None):
    """折れ線のアニメーション。
    frames : [フレーム][系列] の y 配列
    static : アニメーションしない追加トレース(初期形状など)"""
    k = len(names)
    colors = colors or [C1, C2, C3, C4][:k]
    dashes = dashes or ["solid"] * k
    modes = modes or ["lines"] * k

    def traces(ys):
        return [go.Scatter(x=x, y=y, mode=md, name=nm, marker=dict(size=5),
                           line=dict(color=c, dash=d, width=2.5 if i == 0 else 1.8))
                for i, (y, nm, c, d, md) in enumerate(zip(ys, names, colors, dashes, modes))]

    fig = go.Figure(data=traces(frames[0]) + list(static),
                    frames=[go.Frame(data=traces(ys), name=str(i), traces=list(range(k)))
                            for i, ys in enumerate(frames)])
    steps = [dict(method="animate", label=lab,
                  args=[[str(i)], dict(mode="immediate", frame=dict(duration=0, redraw=False),
                                       transition=dict(duration=0))])
             for i, lab in enumerate(labels)]
    fig.update_layout(
        updatemenus=[dict(type="buttons", showactive=False, x=0, y=-0.12, xanchor="left",
                          yanchor="top", direction="left",
                          buttons=[dict(label="▶ 再生", method="animate",
                                        args=[None, dict(frame=dict(duration=duration, redraw=False),
                                                         fromcurrent=True, transition=dict(duration=0))]),
                                   dict(label="■ 停止", method="animate",
                                        args=[[None], dict(mode="immediate",
                                                           frame=dict(duration=0, redraw=False))])])],
        sliders=[dict(active=0, x=0.22, y=-0.08, len=0.78, steps=steps,
                      currentvalue=dict(prefix=label_prefix))],
    )
    layout(fig, title=title, height=height, xlab=xlab, ylab=ylab, yrange=yrange)
    fig.update_layout(margin=dict(b=110))
    return fig


def hsv_to_rgb(h, s, v):
    """numpy 配列版 HSV→RGB(0〜1)"""
    i = np.floor(h * 6).astype(int) % 6
    f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def fmt_c(z, d=4):
    """複素数を a + bi の形の文字列に"""
    z = complex(z)
    re, im = z.real, z.imag
    if abs(re) < 10 ** (-d):
        re = 0.0
    if abs(im) < 10 ** (-d):
        im = 0.0
    if im == 0:
        return f"{re:.{d}f}"
    if re == 0:
        return f"{im:.{d}f} i"
    return f"{re:.{d}f} {'+' if im > 0 else '−'} {abs(im):.{d}f} i"


# ------------------------------------------------------------
# 3D 用
# ------------------------------------------------------------
def arrow3d(origin, vec, color=C1, name="", width=6, head=0.18, showlegend=True):
    """3D の矢印(線 + 円錐)。トレースのリストを返す"""
    o = np.asarray(origin, float)
    v = np.asarray(vec, float)
    L = np.linalg.norm(v)
    if L < 1e-12:
        return [go.Scatter3d(x=[o[0]], y=[o[1]], z=[o[2]], mode="markers",
                             marker=dict(size=4, color=color), name=name, showlegend=showlegend)]
    tip = o + v
    hl = min(head * max(L, 0.5), 0.45 * L)
    base = tip - v / L * hl
    return [
        go.Scatter3d(x=[o[0], base[0]], y=[o[1], base[1]], z=[o[2], base[2]], mode="lines",
                     line=dict(color=color, width=width), name=name, showlegend=showlegend,
                     legendgroup=name, hoverinfo="skip"),
        go.Cone(x=[tip[0]], y=[tip[1]], z=[tip[2]], u=[v[0] / L], v=[v[1] / L], w=[v[2] / L],
                sizemode="absolute", sizeref=hl, anchor="tip", showscale=False,
                colorscale=[[0, color], [1, color]], legendgroup=name, hoverinfo="skip"),
    ]


def layout3d(fig, height=520, title=None, aspect="data", ranges=None):
    scene = dict(aspectmode=aspect, xaxis_title="x", yaxis_title="y", zaxis_title="z")
    if ranges is not None:
        scene.update(xaxis=dict(range=ranges[0], title="x"), yaxis=dict(range=ranges[1], title="y"),
                     zaxis=dict(range=ranges[2], title="z"))
        scene["aspectmode"] = "cube"
    fig.update_layout(height=height, title=title, scene=scene,
                      margin=dict(l=0, r=0, t=40 if title else 10, b=0),
                      legend=dict(orientation="h", yanchor="bottom", y=0.98, x=0))
    return fig


def cones(X, Y, Z, U, V, W, size=0.5, colorscale="Viridis", name="F"):
    """ベクトル場を円錐で描く(色 = 大きさ)"""
    return go.Cone(x=np.ravel(X), y=np.ravel(Y), z=np.ravel(Z), u=np.ravel(U), v=np.ravel(V),
                   w=np.ravel(W), sizemode="scaled", sizeref=size, anchor="tail",
                   colorscale=colorscale, showscale=False, name=name, hoverinfo="skip")


def vec_tex(v, d=3):
    r"""(1,2,3) → (1,\ 2,\ 3)"""
    return r"\left(" + r",\ ".join(f"{float(x):.{d}g}" for x in v) + r"\right)"
