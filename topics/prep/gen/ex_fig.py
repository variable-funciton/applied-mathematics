# 自動で作ったファイル(Project-TS の tools/export_prep.py)。直接編集しない
import math
import re


def _nice_ticks(lo, hi, n=4):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=mag * 10)
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-09:
        out.append(round(t, 10))
        t += step
    return out

def _fmt(v):
    return f'{v:g}'

def _paths_box(spec):
    xs = [q[0] for c in spec['curves'] for q in c['pts']] + [q[0] for q in spec.get('points', [])]
    ys = [q[1] for c in spec['curves'] for q in c['pts']] + [q[1] for q in spec.get('points', [])] + [h for h, _ in spec.get('hlines', [])]
    for x, y, dx, dy, _ in spec.get('arrows', []):
        xs.append(x + dx)
        ys.append(y + dy)
    x0, x1 = (min(0, min(xs)), max(0, max(xs)))
    y0, y1 = (spec.get('ymin', min(0, min(ys))), spec.get('ymax', max(0, max(ys))))
    y0, y1 = (min(0, y0), max(0, y1))
    m = 0.12 * max(x1 - x0, y1 - y0)
    if x1 - x0 < m:
        x0, x1 = (x0 - m / 2, x1 + m)
    if y1 - y0 < m:
        y0, y1 = (y0 - m / 2, y1 + m)
    return (x0, x1, y0, y1)

def _plain(t):
    t = re.sub('\\\\vec\\{(\\w+)\\}', lambda m: '<i>' + m.group(1) + '</i>⃗', t)
    t = re.sub('\\\\d?frac\\{(\\w+)\\}\\{(\\w+)\\}', '\\1/\\2', t)
    t = re.sub('\\\\sqrt\\{(\\w+)\\}', '√\\1', t)
    t = re.sub('\\\\left(?=[(|])|\\\\right(?=[)|])', '', t).replace('\\ell', 'ℓ')
    t = re.sub('\\\\(?:mathrm|text|boldsymbol)\\{([^{}]*)\\}', '\\1', t)
    return t.replace('\\theta', 'θ').replace('\\pi', 'π').replace('\\ ', ' ').replace('\\', '')

def paths_plotly(spec, height=340):
    import plotly.graph_objects as go
    x0, x1, y0, y1 = _paths_box(spec)
    col = {'blue': '#1f3b73', 'red': 'crimson', 'gray': 'gray'}
    fig = go.Figure()
    for c in spec['curves']:
        g = c.get('color') == 'gray'
        fig.add_trace(go.Scatter(x=[q[0] for q in c['pts']], y=[q[1] for q in c['pts']], mode='lines', name=c.get('lab', ''), line=dict(color=col[c.get('color', 'blue')], width=1 if g else 3, dash='dash' if c.get('dash') or (c.get('color') == 'red' and spec.get('legend')) else 'solid'), **dict(fill='toself', fillcolor='rgba(120,120,120,0.3)') if c.get('fill') else {}))
    for h, _ in spec.get('hlines', []):
        fig.add_hline(y=h, line_dash='dash', line_color='gray')
    pts = spec.get('points', [])
    if pts:
        fig.add_trace(go.Scatter(x=[q[0] for q in pts], y=[q[1] for q in pts], mode='markers+text', text=[q[2] for q in pts], textposition='top right', marker=dict(color='black', size=8)))
    for x, y, dx, dy, lab in spec.get('arrows', []):
        fig.add_annotation(x=x + dx, y=y + dy, ax=x, ay=y, xref='x', yref='y', axref='x', ayref='y', showarrow=True, arrowhead=2, arrowcolor='crimson', text=_plain(lab))
    for x, y, lab, pos in spec.get('texts', []):
        fig.add_annotation(x=x, y=y, text=_plain(lab), showarrow=False, xshift=12 * (('right' in pos) - ('left' in pos)), yshift=12 * (('above' in pos) - ('below' in pos)))
    pad = 0.08 * (y1 - y0)
    if not spec.get('axes', True):
        fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor='x'), showlegend=False)
        return fig
    yax = dict(title=spec.get('y', 'y'), range=[y0 - pad, y1 + pad])
    if spec.get('equal'):
        yax['scaleanchor'] = 'x'
    fig.update_layout(height=height, margin=dict(l=40, r=10, t=10, b=40), xaxis=dict(title=spec.get('x', 'x')), yaxis=yax, showlegend=bool(spec.get('legend')))
    return fig

_SIDES = ('above right', 'above left', 'below right', 'below left', 'above', 'below', 'right', 'left')

def place_labels(p, k):
    x0, x1, y0, y1 = _paths_box(p)
    seg = [(c['pts'][i], c['pts'][i + 1]) for c in p['curves'] for i in range(len(c['pts']) - 1)] + [((a[0], a[1]), (a[0] + a[2], a[1] + a[3])) for a in p.get('arrows', [])]
    if p.get('axes', True):
        seg += [((x0, 0), (x1, 0)), ((0, y0), (0, y1))]
    dots = []
    for a, b in seg:
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) * k / 0.06))
        dots += [((a[0] + (b[0] - a[0]) * i / n) * k, (a[1] + (b[1] - a[1]) * i / n) * k) for i in range(n + 1)]
    boxes = []
    if p.get('axes', True):
        boxes += [(-0.3, -0.3, 0, 0), (x1 * k, -0.12, x1 * k + 0.65, 0.12), (-0.12, y1 * k, 0.12, y1 * k + 0.65)]
        if p.get('ticks', True):
            boxes += [(t * k - 0.12, -0.36, t * k + 0.12, -0.05) for t in _nice_ticks(x0, x1) if t] + [(-0.4, t * k - 0.1, -0.05, t * k + 0.1) for t in _nice_ticks(y0, y1) if t]
    marks = [(q[0] * k, q[1] * k) for q in p.get('points', [])]

    def side(q):
        w, h = (0.13 * max(1, len(_plain(q[2]).replace('<i>', '').replace('</i>', '').replace('⃗', ''))) + 0.05, 0.25)
        x, y, best = (q[0] * k, q[1] * k, None)
        for i, s in enumerate(_SIDES):
            g = 0.08
            bx = x + g if 'right' in s else x - g - w if 'left' in s else x - w / 2
            by = y + g if 'above' in s else y - g - h if 'below' in s else y - h / 2
            hit = sum((bx < u < bx + w and by < v < by + h for u, v in dots))
            hit += 25 * sum((bx < b[2] and b[0] < bx + w and (by < b[3]) and (b[1] < by + h) for b in boxes))
            hit += 8 * sum((bx < u < bx + w and by < v < by + h for u, v in marks))
            r = (hit, s != q[3], i)
            if best is None or r < best[0]:
                best = (r, s, (bx, by, bx + w, by + h))
        boxes.append(best[2])
        return (*q[:3], best[1])
    return dict(p, points=[side(q) if q[2] else q for q in p.get('points', [])], texts=[side(q) for q in p.get('texts', [])])
